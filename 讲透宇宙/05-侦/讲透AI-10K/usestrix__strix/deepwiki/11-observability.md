<!-- source: DeepWiki mcp.deepwiki.com · repo usestrix/strix · page 11 Observability · fetched 2026-11-19 -->

# Observability

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [strix/telemetry/README.md](strix/telemetry/README.md)
- [strix/telemetry/__init__.py](strix/telemetry/__init__.py)
- [strix/telemetry/_common.py](strix/telemetry/_common.py)
- [strix/telemetry/posthog.py](strix/telemetry/posthog.py)
- [strix/telemetry/scarf.py](strix/telemetry/scarf.py)
- [tests/test_telemetry_errors.py](tests/test_telemetry_errors.py)
- [tests/test_telemetry_resume.py](tests/test_telemetry_resume.py)

</details>



## Purpose and Scope

The Observability subsystem in Strix encompasses telemetry collection, remote analytics, run diagnostics, and failure reporting. It provides visibility into agent execution, tool calls, error categories, and lifecycle phases while protecting sensitive target data and user privacy [strix/telemetry/README.md:1-27](). 

This is a parent page offering a high-level overview of Strix telemetry and analytics architecture. For detailed breakdowns of specific sub-topics, refer to the child pages:
- [Telemetry and Analytics](#11.1) — PostHog and Scarf integrations, opt-out configuration, event payload sanitization and error resilience.
- [Logging and Run Artifacts](#11.2) — Scan logging setup, run directory paths, session persistence and file descriptors, and the artifacts produced per run.

Sources: [strix/telemetry/README.md:1-27]()

---

## Observability Architecture Overview

The observability architecture bridges high-level diagnostic concepts to specific runtime entities in the codebase, separating remote telemetry reporting from local error tracking and configuration utilities.

Title: Observability Architecture Mapping
```mermaid
graph TB
    subgraph "NaturalLanguageSpace"
        Telemetry["TelemetryAndAnalytics"]
        ErrorTracking["ErrorAndExceptionTracking"]
    end

    subgraph "CodeEntitySpace"
        PostHogModule["strix/telemetry/posthog.py"]
        ScarfModule["strix/telemetry/scarf.py"]
        TelemetryInit["strix/telemetry/__init__.py"]
        CommonModule["strix/telemetry/_common.py"]
    end

    Telemetry --> PostHogModule
    Telemetry --> ScarfModule
    ErrorTracking --> TelemetryInit
    ErrorTracking --> CommonModule
```
Sources: [strix/telemetry/posthog.py:29-56](), [strix/telemetry/scarf.py:31-56](), [strix/telemetry/__init__.py:5-11](), [strix/telemetry/_common.py:87-96]()

---

## Telemetry and Analytics

Strix integrates with PostHog and Scarf to capture anonymized usage telemetry, feature adoption, aggregate vulnerability counts, and failure categories [strix/telemetry/README.md:1-20](). Telemetry is fully optional and can be disabled globally by setting the environment variable `STRIX_TELEMETRY=0` [strix/telemetry/README.md:29-37]().

To protect user confidentiality, all payloads are strictly sanitized. Scan targets, file paths, full LLM prompts, responses, and exception messages or tracebacks are never transmitted; only exception class names, coarse run phases, and aggregate metrics are reported [strix/telemetry/README.md:22-27](), [strix/telemetry/_common.py:87-96]().

For details, see [Telemetry and Analytics](#11.1).

Title: Telemetry Event Dispatch Pipeline
```mermaid
graph LR
    subgraph "NaturalLanguageSpace"
        BeaconDispatch["BeaconDispatch"]
        PayloadSanitization["PayloadSanitization"]
    end

    subgraph "CodeEntitySpace"
        ReportError["strix.telemetry.report_error()"]
        PostHogSend["strix.telemetry.posthog._send()"]
        ScarfSend["strix.telemetry.scarf._send()"]
        CommonProps["strix.telemetry._common.exception_props()"]
    end

    BeaconDispatch --> ReportError
    ReportError --> PostHogSend
    ReportError --> ScarfSend
    PostHogSend --> CommonProps
    ScarfSend --> CommonProps
```
Sources: [strix/telemetry/__init__.py:5-11](), [strix/telemetry/posthog.py:33-56](), [strix/telemetry/scarf.py:35-56](), [strix/telemetry/_common.py:87-96](), [strix/telemetry/README.md:1-37]()

---

## Logging and Run Artifacts

Local diagnostics, execution tracing, and session persistence ensure that run outcomes can be audited and resumed effectively. Run directories, file descriptors, and artifact generation capture the complete state of a scan.

For details, see [Logging and Run Artifacts](#11.2).

Sources: [strix/telemetry/README.md:1-20]()

---

