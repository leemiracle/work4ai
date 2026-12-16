<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-official-plugins · extra page Meshy Backend API · fetched 2026-11-16 -->

# Meshy Backend API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [meshy/dashboard/plugin_api.py](meshy/dashboard/plugin_api.py)
- [meshy/desktop/plugin.js](meshy/desktop/plugin.js)
- [meshy/package.json](meshy/package.json)
- [meshy/sdk.d.ts](meshy/sdk.d.ts)
- [meshy/src/active.ts](meshy/src/active.ts)
- [meshy/src/chat.ts](meshy/src/chat.ts)
- [meshy/src/formats.ts](meshy/src/formats.ts)
- [meshy/src/gallery.ts](meshy/src/gallery.ts)
- [meshy/src/parse-model.ts](meshy/src/parse-model.ts)
- [meshy/src/plugin.tsx](meshy/src/plugin.tsx)
- [meshy/src/progress.tsx](meshy/src/progress.tsx)
- [meshy/src/provenance.ts](meshy/src/provenance.ts)
- [meshy/src/scope.ts](meshy/src/scope.ts)
- [meshy/src/stage.ts](meshy/src/stage.ts)
- [meshy/src/task-card.tsx](meshy/src/task-card.tsx)
- [meshy/src/task-poll.ts](meshy/src/task-poll.ts)
- [meshy/src/upload.ts](meshy/src/upload.ts)
- [meshy/src/views.tsx](meshy/src/views.tsx)
- [meshy/tests/active.test.mjs](meshy/tests/active.test.mjs)
- [meshy/tests/desktop.test.mjs](meshy/tests/desktop.test.mjs)
- [meshy/tests/gallery.test.mjs](meshy/tests/gallery.test.mjs)
- [meshy/tests/test_plugin_api.py](meshy/tests/test_plugin_api.py)
- [meshy/tests/test_plugin_api_desktop.py](meshy/tests/test_plugin_api_desktop.py)
- [meshy/tests/test_plugin_api_hardening.py](meshy/tests/test_plugin_api_hardening.py)
- [meshy/tests/test_plugin_api_tasks.py](meshy/tests/test_plugin_api_tasks.py)

</details>



## Purpose and Scope

The `meshy/dashboard/plugin_api.py` module defines a FastAPI router mounted at `/api/plugins/meshy/` that acts as the backend bridge for the Meshy 3D plugin [meshy/dashboard/plugin_api.py:1-5](). Because the Hermes Desktop renderer and browser sandbox cannot directly read local filesystem assets or execute authenticated calls against the external Meshy API (`api.meshy.ai`), this router handles local file resolution, asset caching, credit balance inquiries, secure network tunneling, and task graph provenance tracking.

Sources: `meshy/dashboard/plugin_api.py:1-32`

---

## FastAPI Router Endpoints and Route Surface Area

The `router` instance exports multiple HTTP endpoints designed to support the desktop UI widgets, workspace gallery, and transcript cards [meshy/dashboard/plugin_api.py:7-32]():

*   `GET /status`: Evaluates whether `MESHY_API_KEY` is configured and queries account credit balance alongside user preferences from `plugins.entries.meshy.settings` [meshy/dashboard/plugin_api.py:8-9](), [meshy/dashboard/plugin_api.py:103-109]().
*   `GET /models`: Returns recent finished Meshy generations, including task IDs, types, prompts, thumbnails, and credit consumption [meshy/dashboard/plugin_api.py:10]() [meshy/tests/test_plugin_api.py:135-145]().
*   `GET /local`: Indexes saved local 3D models (`.glb`, `.gltf`, `.fbx`, `.obj`, `.stl`, `.usdz`, `.3mf`, `.blend`) within `meshy_output/` and project directories [meshy/dashboard/plugin_api.py:11-13]().
*   `GET /file`: Streams byte payloads for validated 3D models, material library files (`.mtl`), or texture images while enforcing strict root sandboxing [meshy/dashboard/plugin_api.py:14-16]().
*   `POST /upload`: Accepts multipart or base64-encoded model payloads from the desktop client and stores them under the plugin upload directory [meshy/dashboard/plugin_api.py:17-19]().
*   `GET /formats`: Enumerates exportable file formats available for a given completed Meshy task [meshy/dashboard/plugin_api.py:20]() [meshy/tests/test_plugin_api_tasks.py:91]()`.
*   `POST /save`: Triggers zero-credit downloads of specific task formats adjacent to target reference paths [meshy/dashboard/plugin_api.py:21]() [meshy/tests/test_plugin_api.py:88-94]().
*   `GET /task`: Probes individual task status, progress percentages, and thumbnails for real-time task cards [meshy/dashboard/plugin_api.py:22-23]() [meshy/src/task-card.tsx:40-41]().
*   `GET /active`: Evaluates progress for an in-flight batch of task IDs (`kind:id,...`) to support status-bar chip updates [meshy/dashboard/plugin_api.py:24-25]() [meshy/src/active.ts:8-11]().
*   `GET /actions`: Retrieves valid follow-up actions (such as texturing, remeshing, or rigging) and associated credit costs [meshy/dashboard/plugin_api.py:26-27]().
*   `POST /provenance`: Records metadata linking a task ID to its generating tool invocation, prompts, source images, and session parameters [meshy/dashboard/plugin_api.py:28-29]().
*   `GET /details`: Aggregates the lineage graph ("Made from") including ancestor task chains, settings, and originating chat transcripts [meshy/dashboard/plugin_api.py:30-32]().

```mermaid
graph TD
    Client["MeshyDesktopFrontend"] -->|"/api/plugins/meshy/status"| Router["FastAPIRouter_router"]
    Client -->|"/api/plugins/meshy/models"| Router
    Client -->|"/api/plugins/meshy/local"| Router
    Client -->|"/api/plugins/meshy/file"| Router
    Client -->|"/api/plugins/meshy/save"| Router
    Client -->|"/api/plugins/meshy/task"| Router
    Client -->|"/api/plugins/meshy/active"| Router
    Router -->|Query Balance & Config| Settings["_settings()"]
    Router -->|Read/Write Files| LocalStore["PluginDataDirectory"]
    Router -->|Proxy & Proxy Guard| MeshyAPI["ExternalMeshyAPI_api.meshy.ai"]

    sub5["Natural Language Space to Code Entity Space"]
    classDef default font-family:monospace;
```

Sources: `meshy/dashboard/plugin_api.py:7-32`, `meshy/dashboard/plugin_api.py:103-110`

---

## Security Invariants and Path Safety

To prevent arbitrary file read vulnerabilities and SSRF exploits, `plugin_api.py` enforces strict structural and cryptographic checks:

*   **File Size Bounds**: `_MAX_FILE_BYTES` restricts asset processing to 128 MB (accommodating high-resolution 4K/8K texture maps while bounding memory consumption) [meshy/dashboard/plugin_api.py:62-63]().
*   **MIME Whitelisting**: `_MODEL_MIME` and `_MIME` dictionaries explicitly map extensions (`.glb`, `.gltf`, `.fbx`, `.obj`, `.stl`, `.usdz`, `.3mf`, `.mtl`, `.png`, `.jpg`, `.jpeg`, `.webp`) to safe MIME types [meshy/dashboard/plugin_api.py:65-69]().
*   **Path Traversal Prevention**: Internal helper functions resolve paths relative to authorized plugin data directories, rejecting relative paths, absolute escapes, and non-whitelisted extensions with `400`, `403`, or `415` HTTP exceptions [meshy/tests/test_plugin_api.py:58-81]().
*   **Redirect and Asset Host Guarding**: External asset downloads via `_open()` restrict HTTP/HTTPS targets to strictly whitelisted CDN domains (`_ASSET_HOSTS = frozenset({"assets.meshy.ai"})`) and schemes (`_ASSET_SCHEMES = frozenset({"https"})`) [meshy/dashboard/plugin_api.py:70-72](), [meshy/tests/test_plugin_api.py:98-104]().

```mermaid
graph TD
    IncomingRequest["HTTP_GET_file_or_remote"] --> CheckPath["_resolve_readable"]
    CheckPath -->|Relative or Traversal| Raise400["HTTPException_400"]
    CheckPath -->|Disallowed Extension| Raise415["HTTPException_415"]
    CheckPath -->|Symlink Target Outside Root| Raise403["HTTPException_403"]
    CheckPath -->|Valid Model/Image Inside Root| StreamBytes["Stream_File_Bytes"]
    
    IncomingRemote["HTTP_GET_remote"] --> CheckHost["Validate_Asset_Host"]
    CheckHost -->|Non-HTTPS or Evil Host| Raise400_Remote["HTTPException_400"]
    CheckHost -->|assets.meshy.ai over HTTPS| SafeDownload["Execute_Guarded_Urlopen"]

    sub5["Asset Security & Redirection Guard"]
    classDef default font-family:monospace;
```

Sources: `meshy/dashboard/plugin_api.py:62-72`, `meshy/tests/test_plugin_api.py:58-104`

---

## Task Probing, Concurrency, and Asset Indexing

Meshy tasks span diverse generation pipelines including text-to-3d, image-to-3d, multi-image pipelines, remeshing, retexturing, rigging, animation, and Creative Lab product stages [meshy/dashboard/plugin_api.py:73-88]().

*   **Endpoint Mapping**: `_TASK_ROUTES` maps high-level task categories to their respective Meshy OpenAPI endpoints [meshy/dashboard/plugin_api.py:76-88]().
*   **Type Normalization**: `_TYPE_ENDPOINT` and `_MODEL_TYPES` reconcile internal record states with canonical Meshy API terminology [meshy/dashboard/plugin_api.py:89-96]().
*   **Rate-Limit Management**: Because Meshy enforces strict rate limits (20 requests/second per API key), probing and list operations use thread pools and controlled concurrency slots (`_FANOUT = 4`) to prevent request starvation [meshy/dashboard/plugin_api.py:98-100]().

Sources: `meshy/dashboard/plugin_api.py:73-100`, `meshy/tests/test_plugin_api_tasks.py:27-38`

---

## Provenance Recording and Lineage Tracking

The `/provenance` and `/details` routes enable the Meshy plugin to maintain a complete contextual history of generative assets:

*   **Lineage Nodes**: Every task record tracks parent task relationships, style parameters, source image identifiers, and credit expenditure [meshy/dashboard/plugin_api.py:28-31]().
*   **Chat Context**: Recorded metadata allows the gallery and transcript viewer to trace an asset back to the exact conversational turn and tool arguments that initiated its creation [meshy/dashboard/plugin_api.py:30-32]() [meshy/src/gallery.ts:28-31]().

Sources: `meshy/dashboard/plugin_api.py:28-32`, `meshy/src/gallery.ts:28-31`

---

