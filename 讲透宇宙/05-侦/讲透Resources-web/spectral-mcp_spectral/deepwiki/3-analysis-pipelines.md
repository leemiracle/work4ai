<!-- source: DeepWiki mcp.deepwiki.com · repo spectral-mcp/spectral · page 3 Analysis Pipelines · fetched 2026-11-16 -->

# Analysis Pipelines

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cli/commands/graphql/analyze_cmd.py](cli/commands/graphql/analyze_cmd.py)
- [cli/commands/mcp/analyze.py](cli/commands/mcp/analyze.py)
- [cli/commands/openapi/analyze/group_endpoints.py](cli/commands/openapi/analyze/group_endpoints.py)
- [cli/commands/openapi/analyze_cmd.py](cli/commands/openapi/analyze_cmd.py)
- [cli/helpers/context.py](cli/helpers/context.py)
- [cli/helpers/correlator.py](cli/helpers/correlator.py)
- [cli/helpers/detect_base_url.py](cli/helpers/detect_base_url.py)
- [cli/helpers/schema/_schema_analysis.py](cli/helpers/schema/_schema_analysis.py)
- [tests/helpers/test_correlator.py](tests/helpers/test_correlator.py)

</details>



The analysis stage is the second phase of the Spectral lifecycle, where raw network traffic captured in `CaptureBundle` objects is transformed into structured API definitions. Spectral provides three distinct pipelines tailored for different output formats and protocols, all supported by a shared infrastructure for schema inference and temporal correlation.

## Pipeline Overview

Spectral implements a "greedy" analysis strategy. Rather than attempting to understand an entire API at once, it iterates through captured traces to identify patterns, group related endpoints, and build semantic models.

### Shared Infrastructure
All pipelines rely on a core set of helpers located in `cli/helpers/`:
*   **`detect_base_url`**: Identifies the primary API host by analyzing frequency and structure of captured URLs [cli/helpers/detect_base_url.py:39-65]().
*   **`correlator`**: Links UI actions (clicks, navigation) to the API calls they triggered by analyzing time windows [cli/helpers/correlator.py:20-55]().
*   **`schema`**: Infers JSON schemas from observed payloads, including advanced detection of dynamic keys and map structures [cli/helpers/schema/_schema_analysis.py:1-7]().

### Analysis Flow Diagram

The following diagram illustrates how the shared components feed into the specialized pipelines.

```mermaid
graph TD
    subgraph "Natural Language Space (LLM)"
        LLM_C["Conversation (cli/helpers/llm.py)"]
        PROMPT["Jinja2 Templates (cli/helpers/prompt.py)"]
    end

    subgraph "Code Entity Space"
        CB["CaptureBundle (cli/commands/capture/types.py)"]
        CORR["correlate() (cli/helpers/correlator.py)"]
        INF["infer_schema() (cli/helpers/schema/_schema_inference.py)"]
        BASE["detect_base_urls() (cli/helpers/detect_base_url.py)"]
        
        CB --> CORR
        CB --> BASE
        
        BASE --> MCP["MCP Pipeline (cli/commands/mcp/analyze.py)"]
        BASE --> OAI["OpenAPI Pipeline (cli/commands/openapi/analyze_cmd.py)"]
        BASE --> GQL["GraphQL Pipeline (cli/commands/graphql/analyze_cmd.py)"]
        
        CORR -.-> OAI
        CORR -.-> GQL
        INF -.-> MCP
        INF -.-> OAI
    end

    LLM_C <--> MCP
    LLM_C <--> OAI
    LLM_C <--> GQL
    PROMPT --> LLM_C
```
**Sources:** [cli/commands/mcp/analyze.py:56-109](), [cli/commands/openapi/analyze_cmd.py:75-106](), [cli/commands/graphql/analyze_cmd.py:66-95](), [cli/helpers/correlator.py:20-55]()

---

## 1. MCP Tool Generation Pipeline
The MCP pipeline is responsible for creating `ToolDefinition` objects that allow AI agents to interact with the discovered API. It uses a greedy trace-consumption loop where the LLM examines a trace and decides whether to create a new tool or skip it as redundant.

*   **Greedy Loop**: `_consume_traces` iterates through the bundle, popping traces and calling `_build_tool` [cli/commands/mcp/analyze.py:65-109]().
*   **Deduplication**: When a tool is built, the pipeline identifies "useless traces" (e.g., identical calls with different IDs) and removes them from the remaining queue [cli/commands/mcp/analyze.py:89-101]().
*   **Persistence**: Discovered tools are saved via `write_tools` to the app's local storage [cli/commands/mcp/analyze.py:58-59]().

For details, see [MCP Tool Generation Pipeline](#3.1).

## 2. OpenAPI Analysis Pipeline
The OpenAPI pipeline generates standard OpenAPI 3.1 YAML specifications for RESTful services. It focuses on endpoint grouping and mechanical extraction followed by LLM-driven semantic enrichment.

*   **Grouping**: Uses the LLM to collapse specific URLs (e.g., `/users/123`) into generalized patterns (e.g., `/users/{id}`) [cli/commands/openapi/analyze/group_endpoints.py:12-48]().
*   **Enrichment**: Adds business descriptions, tags, and human-readable summaries to the mechanically extracted paths.
*   **Correlation**: Uses `Correlation` data to explain *why* an endpoint is called based on user behavior [cli/commands/openapi/analyze_cmd.py:92-105]().

For details, see [OpenAPI Analysis Pipeline](#3.2).

## 3. GraphQL Analysis Pipeline
The GraphQL pipeline extracts types, enums, and queries from captured traffic to assemble a GraphQL SDL (Schema Definition Language) file.

*   **Type Extraction**: Analyzes both the query string and the returned data (including `__typename`) to reconstruct the schema.
*   **APQ Handling**: Resolves Apollo Automatic Persisted Queries if encountered during capture.
*   **SDL Assembly**: Combines extracted fragments into a valid, enriched `.graphql` schema [cli/commands/graphql/analyze_cmd.py:50-60]().

For details, see [GraphQL Analysis Pipeline](#3.3).

## 4. Schema Inference and Correlator
This shared infrastructure provides the "intelligence" used by the pipelines to understand data structures and temporal relationships.

*   **Schema Inference**: The `infer_schema` engine generates JSON Schema from payloads [cli/helpers/schema/_schema_inference.py:19]().
*   **Dynamic Key Detection**: Deterministically detects patterns like UUIDs or dates in object keys to collapse them into `additionalProperties` [cli/helpers/schema/_schema_analysis.py:36-56]().
*   **Time-Window Correlator**: Maps `Context` (UI events) to `Trace` (API calls) within a configurable `DEFAULT_WINDOW_MS` (default 2000ms) [cli/helpers/correlator.py:9-22]().

### Correlation Logic Diagram

This diagram shows how the `correlate` function bridges the gap between user actions in the browser and the resulting network traffic.

```mermaid
sequenceDiagram
    participant B as CaptureBundle
    participant C as correlate()
    participant LLM as LLM Analysis

    B->>C: Provide Contexts (UI Events)
    B->>C: Provide Traces (API Calls)
    Note over C: Sort by timestamp
    loop For each Context
        C->>C: Find Traces where context.ts <= trace.ts < (context.ts + 2s)
    end
    C->>LLM: Return list[Correlation]
    Note right of LLM: LLM uses Correlation.context.meta.element.text<br/>to describe Tool/Endpoint purpose
```
**Sources:** [cli/helpers/correlator.py:37-55](), [cli/helpers/context.py:31-46](), [tests/helpers/test_correlator.py:39-51]()

For details, see [Schema Inference and Correlator](#3.4).

---

