<!-- source: DeepWiki mcp.deepwiki.com · repo Comfy-Org/ComfyUI · page 7 API and Programmatic Usage · fetched 2026-11-19 -->

# API and Programmatic Usage

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [default_workflow.json](default_workflow.json)
- [openapi.yaml](openapi.yaml)
- [tests-unit/server_test/test_ws_workflow_metadata.py](tests-unit/server_test/test_ws_workflow_metadata.py)

</details>



## Purpose and scope

This page introduces the interfaces used to control ComfyUI programmatically and explains how they fit together: HTTP requests submit work and retrieve resources, WebSocket messages support live monitoring, workflow JSON represents the graph, and ComfyAPI Latest provides a framework for Python-side extensions. Detailed specifications belong to the child pages.

Sources: [openapi.yaml:3-86](), [tests-unit/server_test/test_ws_workflow_metadata.py:30-75]()

## Programmatic interface overview

The API topics form a path from a client’s workflow representation to execution and monitoring. Asset schemas also describe resources that clients may need to reference or manage. For endpoint details, see [REST API Reference](#7.1); for event details, see [WebSocket Protocol](#7.2); for graph structure, see [Workflow JSON Format](#7.3); and for Python extension interfaces, see [ComfyAPI Latest Framework](#7.4).

Sources: [openapi.yaml:3-86](), [tests-unit/server_test/test_ws_workflow_metadata.py:30-75]()

### From client intent to server-side entities

**Diagram: Workflow submission and live monitoring**

```mermaid
flowchart LR
    Client["Programmatic client"]
    Workflow["Workflow JSON"]
    Prompt["/prompt"]
    PromptServer["PromptServer"]
    Execution["Workflow execution"]
    WebSocket["WebSocket messages"]
    Events["executing / executed / execution_success"]
    Client --> Workflow --> Prompt --> PromptServer --> Execution
    PromptServer --> WebSocket --> Events --> Client
```

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:18-33](), [tests-unit/server_test/test_ws_workflow_metadata.py:42-75]()

### From generated output to asset representation

**Diagram: Asset concepts in the API schema**

```mermaid
flowchart LR
    Output["Generated output"]
    Asset["Asset"]
    Identity["id / hash"]
    Metadata["name / mime_type / tags"]
    Preview["preview_id / preview_url"]
    Loader["loader_path"]
    Output --> Asset
    Asset --> Identity
    Asset --> Metadata
    Asset --> Preview
    Asset --> Loader
```

Sources: [openapi.yaml:3-86]()

## REST API overview

The HTTP API is the request/response surface for programmatic interaction. The child reference covers workflow submission, queue and history queries, node information, output viewing, execution control, system statistics, model management, jobs, and assets. The provided OpenAPI schema defines an `Asset` with identifiers, content metadata, preview fields, and a `loader_path` intended for loader widgets. For details, see [REST API Reference](#7.1).

Sources: [openapi.yaml:3-86]()

## WebSocket protocol overview

The WebSocket protocol complements HTTP by carrying execution-related messages to clients. Tests exercise `PromptServer.send_sync` with events including `executing`, `executed`, and `execution_success`; they also verify that workflow metadata can be attached to eligible outgoing messages, while status and binary messages are left unchanged. For the event catalog and binary payload details, see [WebSocket Protocol](#7.2).

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:18-75]()

## Workflow JSON format

Workflow JSON is the graph representation used by programmatic workflows. The server-side tests show workflow metadata being read from `extra_pnginfo.workflow`, including an `id`, and carried as `workflow_id` when valid. The child page covers node definitions, connections, metadata, and blueprint/subgraph structures. For details, see [Workflow JSON Format](#7.3).

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:113-165]()

## ComfyAPI Latest Framework

ComfyAPI Latest is the Python-side framework topic in this API section. Its child page covers the execution and caching interfaces, UI helpers, feature flags, async-to-sync bridging, and API versioning. This overview does not prescribe implementation details; see [ComfyAPI Latest Framework](#7.4) for the framework reference.

Sources: [tests-unit/server_test/test_ws_workflow_metadata.py:9-10]()

## Related pages

- [REST API Reference](#7.1)
- [WebSocket Protocol](#7.2)
- [Workflow JSON Format](#7.3)
- [ComfyAPI Latest Framework](#7.4)

Sources: [openapi.yaml:3-86](), [tests-unit/server_test/test_ws_workflow_metadata.py:18-33]()

---

