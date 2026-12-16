<!-- source: DeepWiki mcp.deepwiki.com · repo Tracer-Cloud/opensre · page 9 Infrastructure & Platform Services · fetched 2026-11-19 -->

# Infrastructure & Platform Services

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bootstrap/frozen_ca_bundle.py](bootstrap/frozen_ca_bundle.py)
- [bootstrap/process.py](bootstrap/process.py)
- [config/constants/analytics.py](config/constants/analytics.py)
- [config/constants/tls.py](config/constants/tls.py)
- [infrastructure/analytics/METRICS.md](infrastructure/analytics/METRICS.md)
- [infrastructure/analytics/README.md](infrastructure/analytics/README.md)
- [infrastructure/analytics/capture.py](infrastructure/analytics/capture.py)
- [infrastructure/analytics/events.py](infrastructure/analytics/events.py)
- [infrastructure/analytics/prompt_log/recorder.py](infrastructure/analytics/prompt_log/recorder.py)
- [infrastructure/analytics/provider.py](infrastructure/analytics/provider.py)
- [infrastructure/analytics/react_turn.py](infrastructure/analytics/react_turn.py)
- [infrastructure/deployment/packaging/release_manifest.py](infrastructure/deployment/packaging/release_manifest.py)
- [opensre.spec](opensre.spec)
- [surfaces/cli/__main__.py](surfaces/cli/__main__.py)
- [surfaces/cli/app.py](surfaces/cli/app.py)
- [surfaces/cli/commands/package_smoke.py](surfaces/cli/commands/package_smoke.py)
- [surfaces/cli/telemetry.py](surfaces/cli/telemetry.py)
- [tests/analytics/_integrity_process.py](tests/analytics/_integrity_process.py)
- [tests/analytics/test_capture.py](tests/analytics/test_capture.py)
- [tests/analytics/test_integrity_environments.py](tests/analytics/test_integrity_environments.py)
- [tests/analytics/test_provider.py](tests/analytics/test_provider.py)
- [tests/analytics/test_react_turn.py](tests/analytics/test_react_turn.py)
- [tests/bootstrap/test_frozen_ca_bundle.py](tests/bootstrap/test_frozen_ca_bundle.py)
- [tests/bootstrap/test_process.py](tests/bootstrap/test_process.py)
- [tests/cli/test_exception_reporting.py](tests/cli/test_exception_reporting.py)
- [tests/cli/test_main.py](tests/cli/test_main.py)
- [tests/cli/test_package_smoke.py](tests/cli/test_package_smoke.py)
- [tests/cli/test_version_cmd.py](tests/cli/test_version_cmd.py)
- [tests/packaging/test_frozen_entrypoint.py](tests/packaging/test_frozen_entrypoint.py)
- [tests/packaging/test_release_manifest.py](tests/packaging/test_release_manifest.py)

</details>



The `infrastructure/` subsystem provides core platform services across OpenSRE, including anonymous usage analytics, operational observability, safety guardrails, file storage synchronization, and release packaging. This page serves as a high-level overview of these foundational components. For granular technical details, refer to the child pages:
- [Analytics & Usage Tracking](#9.1)
- [Observability, Safety & Sandbox](#9.2)
- [File Storage & Remote Sync](#9.3)
- [Packaging & Deployment](#9.4)

---

## 9.1 Analytics & Usage Tracking

OpenSRE tracks high-level product usage through an asynchronous, non-blocking queue (`queue.Queue`) backed by a background worker thread (`infrastructure/analytics/provider.py`) [infrastructure/analytics/provider.py:25-48](). Events conform to a strict schema version and are signed via HMAC-SHA256 headers before posting to the analytics ingestion API (`infrastructure/analytics/README.md`) [infrastructure/analytics/README.md:1-37]().

*   **Anonymous Identity**: Installs generate a persistent `anonymous_id` stored locally at `~/.opensre/anonymous_id` using atomic file locking [infrastructure/analytics/provider.py:39-62]().
*   **Event Vocabulary**: Structured lifecycle events are defined via the `Event` `StrEnum` (`infrastructure/analytics/events.py`), covering command invocations, onboarding milestones, and agent actions [infrastructure/analytics/events.py:7-81]().
*   **Opt-Out Controls**: Users can explicitly opt out of telemetry by setting environment variables such as `OPENSRE_NO_TELEMETRY=1`, `OPENSRE_ANALYTICS_DISABLED=1`, or `DO_NOT_TRACK=1` [infrastructure/analytics/provider.py:171-178]().

For details, see [Analytics & Usage Tracking](#9.1).

Sources: [infrastructure/analytics/provider.py:25-178](), [infrastructure/analytics/events.py:7-81](), [infrastructure/analytics/README.md:1-37]()

---

## 9.2 Observability, Safety & Sandbox

The observability and safety layers combine error reporting, tracing, PII masking, and network-isolated code execution.
*   **Observability**: Integrates Sentry for structured error reporting (`infrastructure/observability/errors/sentry.py`) [test/cli/test_main.py:128-130]() while stripping sensitive context from exception payloads.
*   **Safety Sandbox**: The Python execution runner (`infrastructure/safety/sandbox/runner.py`) isolates generated code by blocking network sockets, restricting filesystem writes, and overriding dangerous subprocess primitives [infrastructure/safety/sandbox/runner.py:1-101]().
*   **Guardrails & Masking**: Enforces kill switches and PII masking before data exits the local process boundary.

For details, see [Observability, Safety & Sandbox](#9.2).

Sources: [infrastructure/analytics/provider.py:128-130](), [infrastructure/safety/sandbox/runner.py:1-101]()

---

## 9.3 File Storage & Remote Sync

The file storage subsystem (`infrastructure/filestorage`) abstracts storage providers (S3, Vercel Blob, and local disk) behind a unified registry service. It enforces bucket exposure rules and exclusion filters, powering the remote-sync push/pull workflow used to share session artifacts across environments.

For details, see [File Storage & Remote Sync](#9.3).

---

## 9.4 Packaging & Deployment

OpenSRE supports packaging via PyInstaller (`opensre.spec`) and containerization via Dockerfiles (`infrastructure/deployment`) [opensre.spec:1-75]().
*   **Release Manifest**: Defines deterministic code and data inputs, hidden imports, and skill file bundling requirements (`infrastructure/deployment/packaging/release_manifest.py`) [tests/packaging/test_release_manifest.py:9-13]().
*   **Distribution**: Manages version synchronization (`sync_release_version`), EC2 deployment assets, and Cloudflare installation proxies.

For details, see [Packaging & Deployment](#9.4).

Sources: [opensre.spec:1-75](), [tests/packaging/test_release_manifest.py:9-13]()

---

### Relationship Diagrams

**Analytics and Observability Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        CLI["User CLI Command"]
        AgentTurn["Agent ReAct Turn"]
    end

    subgraph "Code_Entity_Space"
        App["surfaces.cli.app"]
        Provider["infrastructure.analytics.provider.get_analytics()"]
        Events["infrastructure.analytics.events.Event"]
        Sentry["infrastructure.observability.errors.sentry"]
    end

    subgraph "External_Sinks"
        PostHog["PostHog Ingest API"]
        SentryAPI["Sentry Error Reporting"]
    end

    CLI --> App
    AgentTurn --> App
    App --> Provider
    Provider --> Events
    Provider --> PostHog
    App --> Sentry
    Sentry --> SentryAPI
```
Sources: [infrastructure/analytics/provider.py:25-48](), [infrastructure/analytics/events.py:7-81](), [surfaces/cli/app.py:36-49]()

**Safety Sandbox & Packaging Architecture**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        PythonTool["Python Code Execution Tool"]
        BuildCmd["PyInstaller Release Build"]
    end

    subgraph "Code_Entity_Space"
        Runner["infrastructure.safety.sandbox.runner.run_python_sandbox"]
        Spec["opensre.spec"]
        Manifest["infrastructure.deployment.packaging.release_manifest"]
    end

    subgraph "Enforced_Boundaries"
        SocketBlock["_BlockedSocket Network Guard"]
        FileBlock["_restricted_open FS Guard"]
        Bundle["PyInstaller Onedir/Onefile Bundle"]
    end

    PythonTool --> Runner
    Runner --> SocketBlock
    Runner --> FileBlock
    BuildCmd --> Spec
    Spec --> Manifest
    Manifest --> Bundle
```
Sources: [infrastructure/safety/sandbox/runner.py:42-101](), [opensre.spec:1-75](), [tests/packaging/test_release_manifest.py:9-13]()

***

### Child Pages
- [Analytics & Usage Tracking](#9.1)
- [Observability, Safety & Sandbox](#9.2)
- [File Storage & Remote Sync](#9.3)
- [Packaging & Deployment](#9.4)

---

