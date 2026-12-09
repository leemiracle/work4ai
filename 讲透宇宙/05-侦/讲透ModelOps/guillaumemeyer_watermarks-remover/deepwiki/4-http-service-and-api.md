<!-- source: DeepWiki mcp.deepwiki.com · repo guillaumemeyer/watermarks-remover · page 4 HTTP Service and API · fetched 2026-11-28 -->

# HTTP Service and API

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [service/scripts/server.py](service/scripts/server.py)
- [skills/remove-ai-marks/SKILL.md](skills/remove-ai-marks/SKILL.md)
- [tests/test_http_server.py](tests/test_http_server.py)

</details>



This page provides a high-level overview of the HTTP service architecture implemented in `service/scripts/server.py`. The service provides a standard library-based HTTP interface that allows agent skills, web clients, and external tools to interact with the multi-vendor watermark removal and inspection pipelines over a REST API without requiring a local Python runtime or dependencies [README.md:16, service/scripts/server.py:2-5]. 

For granular details on specific endpoints, request validation, authentication, and container deployment, see the child pages:
- [Endpoints and Request Handling](#4.1)
- [Docker and Compose Deployment](#4.2)

---

## Architecture of `server.py` and Stdlib HTTP Stack

The service is built entirely on Python's standard library using `ThreadingHTTPServer` and `BaseHTTPRequestHandler` [service/scripts/server.py:54] to handle concurrent requests safely. Payloads are transmitted using a base64 JSON envelope where binary files and text contents are encoded to ensure safe transport over JSON [README.md:34, service/scripts/server.py:11-16]. 

To safeguard the server against denial-of-service vectors, incoming request sizes are bounded by `MAX_BODY_BYTES`, which accounts for base64 inflation relative to `MAX_INPUT_BYTES` [service/scripts/server.py:96-98]. Security hardening features include optional bearer token authentication (`API_KEY`) [service/scripts/server.py:33-35, 94], atomic temporary file generation, binary-as-text guards, and unprivileged container execution [service/scripts/server.py:33-36].

```mermaid
graph TD
    Client["ClientRequest"] -->|"HTTP POST/GET"| Handler["server.BaseHTTPRequestHandler"]
    Handler -->|"Dispatch"| Server["server.ThreadingHTTPServer"]
    Server -->|"Validate Payload"| Envelope["MAX_BODY_BYTES"]
    Envelope -->|"Decode base64"| Dispatcher["format_dispatch.classify_bytes"]
    Dispatcher -->|"Route Pipeline"| Backend["inspect_image / clean_text / clean_container"]
```
*Figure 1: HTTP request handling and pipeline dispatch flow.*

Sources: [service/scripts/server.py:33-98]()

---

## Overview of Endpoint Categories

The HTTP API exposes a comprehensive set of endpoints for service health discovery, capability probing, OpenAPI specification generation, and single-file or batch processing of text, images, AV media, and documents [service/scripts/server.py:7-24]. 

- **Discovery and Introspection**: `/health`, `/capabilities`, and `/openapi.json` report service version status, runtime dependencies, optional binary availability, and dynamic OpenAPI 3.0.3 definitions [service/scripts/server.py:8-10, tests/test_http_server.py:114-127].
- **Single-File Operations**: `/inspect`, `/detect`, `/clean`, and `/watermark` accept base64-encoded file payloads along with operational parameters and return structured JSON reports and processed assets [service/scripts/server.py:11-16].
- **Batch Operations**: `/inspect/batch`, `/detect/batch`, `/clean/batch`, and `/watermark/batch` process multiple items concurrently while ensuring per-item error isolation so that individual file failures never abort the entire batch [service/scripts/server.py:17-31].

For detailed schemas, request/response formats, error codes, and bearer token handling, see [Endpoints and Request Handling](#4.1).

Sources: [service/scripts/server.py:7-31](), [tests/test_http_server.py:107-140]()

---

## Containerized Deployment and Sidecars

The HTTP service is designed to run inside containerized environments using `service/Dockerfile` alongside specialized sidecar images [README.md:16, service/scripts/server.py:35]. The container environment pre-configures optional CLI binaries and heavy AI research backends such as MarkLLM, SynthID, and CtrlRegen [skills/remove-ai-marks/SKILL.md:58-64].

At startup, `server.py` queries the runtime environment to determine which optional tools (such as `c2patool`, `exiftool`, `qpdf`, `ghostscript`, and `ffmpeg`) are accessible and fully functional via `_tool_usable()` [service/scripts/server.py:170-176]. This capability probing mechanism ensures that `/capabilities` accurately reflects the server's remediation power [skills/remove-ai-marks/SKILL.md:58-65].

```mermaid
graph TD
    Server["service/scripts/server.py"] -->|"Probe Binary"| Capability["_tool_usable"]
    Capability -->|"Check PATH and Execution"| Binaries["c2patool / exiftool / qpdf / ghostscript / ffmpeg"]
    Server -->|"Expose Status"| Endpoint["GET /capabilities"]
    Endpoint -->|"JSON Report"| Client["Agent Skill or UI"]
```
*Figure 2: Capability probing and sidecar integration architecture.*

For instructions on configuring Docker compose profiles, environment variables, and release workflows, see [Docker and Compose Deployment](#4.2).

Sources: [service/scripts/server.py:170-176](), [skills/remove-ai-marks/SKILL.md:58-65]()

---

