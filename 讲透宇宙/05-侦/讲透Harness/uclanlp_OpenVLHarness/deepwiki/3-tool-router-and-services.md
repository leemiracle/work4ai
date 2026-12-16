<!-- source: DeepWiki mcp.deepwiki.com · repo uclanlp/OpenVLHarness · page 3 Tool Router and Services · fetched 2026-11-13 -->

# Tool Router and Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [evaluation_kit/dataset/scripts/README.md](evaluation_kit/dataset/scripts/README.md)
- [openvlharness/bootstrap.py](openvlharness/bootstrap.py)
- [openvlharness/services/degradation.py](openvlharness/services/degradation.py)
- [openvlharness/services/server.py](openvlharness/services/server.py)
- [openvlharness/services/tools/README.md](openvlharness/services/tools/README.md)
- [openvlharness/services/tools/camera_trajectory/README.md](openvlharness/services/tools/camera_trajectory/README.md)
- [openvlharness/services/tools/depth_estimation/README.md](openvlharness/services/tools/depth_estimation/README.md)
- [openvlharness/services/tools/ocr/README.md](openvlharness/services/tools/ocr/README.md)
- [openvlharness/services/tools/python_coding_agent/tool.py](openvlharness/services/tools/python_coding_agent/tool.py)
- [tests/conftest.py](tests/conftest.py)
- [tests/test_offline_guard.py](tests/test_offline_guard.py)
- [tests/test_security_boundaries.py](tests/test_security_boundaries.py)
- [tests/test_services.py](tests/test_services.py)

</details>



The tool router and services layer of OpenVLHarness provides a unified FastAPI-based execution gateway (`[openvlharness/services/server.py:1-130]`). It decouples the main agent runtime from heavy GPU-backed perception models, external search APIs, and local code executors. The router manages thread-pooled concurrency, process-wide degradation telemetry, and strict security boundaries to ensure robust multimodal tool orchestration.

---

## Architecture and Overview

The tool router (`[openvlharness/services/server.py:76-130]`) initializes a FastAPI application from an agent system configuration. It instantiates requested tool wrappers, enforces backend-specific semaphore limits, and exposes public discovery endpoints (`/health`, `/tools`, `/llm-schema`, `/env`, and `/backend-status`) (`[openvlharness/services/server.py:131-155]()`).

```mermaid
graph TD
    A["MainAgent"] -->|"ToolClient.execute()"| B["FastAPI App (openvlharness/services/server.py)"]
    B --> C["BACKEND_GROUPS (openvlharness/services/server.py)"]
    C --> D["Perception Backends (sam3, dino, ocr, depth)"]
    C --> E["Search & Web Backends (serper_*)"]
    C --> F["Coding Agent (python_coding_agent)"]
    
    subgraph "Server State"
        B --> G["Semaphore Limits (DEFAULT_LIMITS)"]
        B --> H["Degradation Telemetry (openvlharness/services/degradation.py)"]
    end
```
*Sources: [openvlharness/services/server.py:22-130](), [openvlharness/services/degradation.py:1-42]()*

---

## Backend Groups and Concurrency Limits

To prevent resource exhaustion across parallel inference tasks, the router groups tools into distinct backend categories governed by process-level semaphores (`[openvlharness/services/server.py:22-30]()`). 

| Backend Group | Managed Capabilities | Default Concurrency Limit (`DEFAULT_LIMITS`) |
| --- | --- | --- |
| `depth` | `depth_estimation`, `camera_trajectory` | `1` |
| `sam3` | `sam3_segment` | `1` |
| `dino` | `grounding_dino` | `2` |
| `ocr` | `ocr` | `10` |
| `webpage` | `serper_webpage_visit` | `8` |
| `search` | `serper_text_search`, `serper_image_search` | `4` |
| `coding` | `python_coding_agent` | `10` |

For details on configuration and deployment requirements, see the tool deployment guide (`[openvlharness/services/tools/README.md:1-75]()`).

*Sources: [openvlharness/services/server.py:22-30](), [openvlharness/services/tools/README.md:62-70]()*

---

## Child Pages & Sub-Topics

The following child sections cover individual tool backends, execution environments, and reliability mechanics in detail:

- **[Perception Tools (SAM3, GroundingDINO, OCR, Depth, Camera Trajectory, Zoom)](#3.1)** — Covers GPU-backed perception backends, raw server wrappers, installation scripts (`install.sh`), visualization helpers (Matplotlib bird's-eye views), and spatial interpretation.
- **[Search and Web Tools (Serper)](#3.2)** — Covers `SerperClient` infrastructure, text search, image search (Lens) with multimodal reranking, and webpage extraction with anti-bot handling.
- **[Image Upload and Hosting](#3.3)** — Covers `upload_image_bytes` providers (GCS/S3/local), content-hash deduplication, the `image_host` FastAPI service, and public URL reachability verifications.
- **[Python Coding Agent and Local Executor](#3.4)** — Covers the code-generating sub-agent (`[openvlharness/services/tools/python_coding_agent/tool.py:1-159]()`), the rich data catalog of bindings, and the sandboxed subprocess execution engine.
- **[Reliability: Retries, Degradation, and Security Boundaries](#3.5)** — Covers exponential backoff policies, degradation telemetry counters (`[openvlharness/services/degradation.py:24-43]()`), `/backend-status` inspection, and strict argument whitelisting preventing untrusted overrides of internal infrastructure parameters.

---

## Degradation Telemetry

When downstream components fail gracefully (e.g., a summarizer times out and a tool falls back to raw text results), the event is invisible to HTTP status codes. OpenVLHarness tracks these occurrences using process-wide monotonic degradation counters (`[openvlharness/services/degradation.py:1-42]()`). 

```mermaid
graph TD
    A["Tool Execution"] -->|"Component Timeout / Fallback"| B["degradation.record(kind, tool, reason)"]
    B --> C["_COUNTS & _LAST Dicts (degradation.py)"]
    C --> D["GET /backend-status Endpoint (server.py)"]
```
*Sources: [openvlharness/services/degradation.py:1-42](), [openvlharness/services/server.py:154-155]()*

*Sources: [openvlharness/services/server.py:1-155](), [openvlharness/services/degradation.py:1-49](), [openvlharness/services/tools/README.md:1-108]() *

---

