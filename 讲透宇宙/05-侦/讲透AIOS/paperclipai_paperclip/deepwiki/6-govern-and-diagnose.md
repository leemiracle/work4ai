<!-- source: DeepWiki mcp.deepwiki.com · repo paperclipai/paperclip · page 6 Govern and Diagnose · fetched 2026-11-16 -->

# Govern and Diagnose

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/sentry-contract.yml](.github/workflows/sentry-contract.yml)
- [doc/LOW-TRUST-PRESETS.md](doc/LOW-TRUST-PRESETS.md)
- [doc/observability.md](doc/observability.md)
- [doc/plans/2026-10-15-retained-reader-query-batches.md](doc/plans/2026-10-15-retained-reader-query-batches.md)
- [packages/paperclip-runner/src/drivers/acpx/provider-failure.ts](packages/paperclip-runner/src/drivers/acpx/provider-failure.ts)
- [packages/paperclip-runner/src/drivers/opencode/provider-failure.ts](packages/paperclip-runner/src/drivers/opencode/provider-failure.ts)
- [packages/paperclip-runner/src/drivers/provider-failure.test.ts](packages/paperclip-runner/src/drivers/provider-failure.test.ts)
- [server/scripts/benchmark-workspace-admission.ts](server/scripts/benchmark-workspace-admission.ts)
- [server/src/__tests__/authorization-service.test.ts](server/src/__tests__/authorization-service.test.ts)
- [server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts](server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts)
- [server/src/__tests__/issues-goal-context-routes.test.ts](server/src/__tests__/issues-goal-context-routes.test.ts)
- [server/src/__tests__/low-trust-red-team-routes.test.ts](server/src/__tests__/low-trust-red-team-routes.test.ts)
- [server/src/__tests__/native-run-projection-work.test.ts](server/src/__tests__/native-run-projection-work.test.ts)
- [server/src/__tests__/repository-root-reader-queries.test.ts](server/src/__tests__/repository-root-reader-queries.test.ts)
- [server/src/__tests__/run-failure-sentry-real-sdk.test.ts](server/src/__tests__/run-failure-sentry-real-sdk.test.ts)
- [server/src/__tests__/run-failure-sentry.test.ts](server/src/__tests__/run-failure-sentry.test.ts)
- [server/src/__tests__/sentry-dynamic-import-provenance.test.ts](server/src/__tests__/sentry-dynamic-import-provenance.test.ts)
- [server/src/__tests__/sentry.test.ts](server/src/__tests__/sentry.test.ts)
- [server/src/__tests__/task-workspace-repositories-persistence.test.ts](server/src/__tests__/task-workspace-repositories-persistence.test.ts)
- [server/src/__tests__/task-workspace-source-copy-privacy.test.ts](server/src/__tests__/task-workspace-source-copy-privacy.test.ts)
- [server/src/sentry-dynamic-import-provenance.ts](server/src/sentry-dynamic-import-provenance.ts)
- [server/src/sentry.ts](server/src/sentry.ts)
- [server/src/services/__tests__/run-failure-diagnostics.test.ts](server/src/services/__tests__/run-failure-diagnostics.test.ts)
- [server/src/services/__tests__/run-failure-report-project-access.test.ts](server/src/services/__tests__/run-failure-report-project-access.test.ts)
- [server/src/services/__tests__/run-failure-report.test.ts](server/src/services/__tests__/run-failure-report.test.ts)
- [server/src/services/adapter-execution-control.test.ts](server/src/services/adapter-execution-control.test.ts)
- [server/src/services/adapter-execution-control.ts](server/src/services/adapter-execution-control.ts)
- [server/src/services/adapter-stop-timeout.ts](server/src/services/adapter-stop-timeout.ts)
- [server/src/services/authorization.ts](server/src/services/authorization.ts)
- [server/src/services/execution-workspace-repositories.ts](server/src/services/execution-workspace-repositories.ts)
- [server/src/services/execution-workspace-source-roots.ts](server/src/services/execution-workspace-source-roots.ts)
- [server/src/services/low-trust-runtime-containment.ts](server/src/services/low-trust-runtime-containment.ts)
- [server/src/services/native-runtime/native-provider-failure-evidence.ts](server/src/services/native-runtime/native-provider-failure-evidence.ts)
- [server/src/services/native-runtime/native-provider-failure.integration.test.ts](server/src/services/native-runtime/native-provider-failure.integration.test.ts)
- [server/src/services/native-runtime/native-provider-failure.test.ts](server/src/services/native-runtime/native-provider-failure.test.ts)
- [server/src/services/native-runtime/native-provider-failure.ts](server/src/services/native-runtime/native-provider-failure.ts)
- [server/src/services/native-runtime/native-run-failure-explanation.test.ts](server/src/services/native-runtime/native-run-failure-explanation.test.ts)
- [server/src/services/native-runtime/native-run-failure-explanation.ts](server/src/services/native-runtime/native-run-failure-explanation.ts)
- [server/src/services/native-runtime/native-run-projection.ts](server/src/services/native-runtime/native-run-projection.ts)
- [server/src/services/run-failure-diagnostics.ts](server/src/services/run-failure-diagnostics.ts)
- [server/src/services/run-failure-report.ts](server/src/services/run-failure-report.ts)
- [server/src/services/trust-preset-resolver.ts](server/src/services/trust-preset-resolver.ts)

</details>



The purpose of this page is to provide contributors with an evidence-first investigation map for authorization, spend, work state, and deliverable failures within the Paperclip control plane. Company isolation, checkout atomicity, governed approvals, budget enforcement, and mutation audit history are managed directly by the server control plane. 

As a parent page, this chapter provides a high-level overview of the control and diagnostic subsystems. For full details on each sub-topic, refer to the respective child pages linked below.

```mermaid
graph TD
    sub1["6.1 Authentication, Authorization, and Company Isolation"]
    sub2["6.2 Budgets, Costs, and Usage"]
    sub3["6.3 Documents, Artifacts, and Storage"]
    sub4["6.4 Run Logs, Observability, and Telemetry"]
    sub5["6.5 Instance Settings, Feature Gates, and Idle Sleep"]
    sub6["6.6 Activity Audit History"]

    Parent["Govern and Diagnose"] --> sub1
    Parent --> sub2
    Parent --> sub3
    Parent --> sub4
    Parent --> sub5
    Parent --> sub6

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [server/src/services/authorization.ts:62-131](), [doc/observability.md:3-16]()

---

## 6.1 Authentication, Authorization, and Company Isolation

Incoming requests are securely mapped to an authenticated `AuthorizationActor` before any action can be executed [server/src/services/authorization.ts:62-92](). The system enforces strict multi-company isolation boundaries, ensuring that API tokens, actor keys, and session cookies cannot cross company lines or bypass resource and action permission checks [server/src/services/authorization.ts:1-25](). Provider-level permission settings do not substitute for internal Paperclip authority or access control boundaries.

For details, see [Authentication, Authorization, and Company Isolation](#6.1).

Sources: [server/src/services/authorization.ts:62-131](), [server/src/services/authorization.ts:1-25]()

---

## 6.2 Budgets, Costs, and Usage

Execution runs consume LLM tokens and incur measurable resource costs. The control plane tracks usage metrics and attributes them directly to specific agents, projects, and companies. When budgets are exhausted or usage limits are breached, execution runs are automatically gated, requiring manual operator intervention or policy adjustment to proceed. The `paperclip.budgets` OpenTelemetry tracer records budget lifecycle events such as `budget.admission.evaluate` and `budget.accounting.transaction` [doc/observability.md:46-51]().

For details, see [Budgets, Costs, and Usage](#6.2).

Sources: [doc/observability.md:46-51]()

---

## 6.3 Documents, Artifacts, and Storage

Raw files generated by agent sessions must be promoted into durable, authorized, and inspectable work products rather than relying on transient local files or unverified transcript claims. The system securely stores and indexes deliverables so they are accessible through the board UI and review workflows. Work product services handle the lifecycle of creating, updating, and querying these durable artifacts [server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts:69-76]().

For details, see [Documents, Artifacts, and Storage](#6.3).

Sources: [server/src/__tests__/issue-agent-mutation-ownership-routes.test.ts:69-76]()

---

## 6.4 Run Logs, Observability, and Telemetry

Troubleshooting requires a clear understanding of where diagnostic data flows. Paperclip separates diagnostics into distinct paths: local run logs stored in durable database tables (`heartbeat_run_events`), operator-configured OpenTelemetry observability, and opt-out first-party telemetry. Each path addresses a unique operational question without intermingling sensitive work products.

### Observability Data Flow

```mermaid
graph TD
    Server[Paperclip Server] --> OTelAPI{OpenTelemetry API};
    OTelAPI --> OTelSDK{OpenTelemetry SDK};
    OTelSDK --> Exporter{OTLP Exporter};
    Exporter --> Destination[OTLP Collector/Destination];

    subgraph LocalDiagnostics
        Server --> LocalEvents[heartbeat_run_events Table];
        Server --> Timing[Server-Timing Headers];
    end

    subgraph FirstPartyTelemetry
        Server --> Telemetry[Telemetry Data Contract];
    end

    classDef default fill:none,stroke:#000,stroke-width:1px;
```
Sources: [doc/observability.md:3-16](), [doc/observability.md:93-96]()

OpenTelemetry is opt-in and produces traces only, with no metrics or logs exported by this integration [doc/observability.md:9-10](). The `@opentelemetry/api` is a normal dependency, but the SDK and exporters are optional peer dependencies loaded dynamically when `OTEL_EXPORTER_OTLP_ENDPOINT` is set [doc/observability.md:13-24](). Run failure diagnostics are collected by `collectRunFailureDiagnostics` [server/src/services/run-failure-diagnostics.ts:5]() and reported via `reportRunFailure` [server/src/services/run-failure-report.ts:32](), which captures events to Sentry if configured [server/src/sentry.ts:130]().

For details, see [Run Logs, Observability, and Telemetry](#6.4).

Sources: [doc/observability.md:9-16](), [server/src/services/run-failure-diagnostics.ts:5](), [server/src/services/run-failure-report.ts:32](), [server/src/sentry.ts:130]()

---

## 6.5 Instance Settings, Feature Gates, and Idle Sleep

Instance-level settings and feature catalogs govern global behavior across companies and runners. Experimental gates are resolved dynamically at runtime, allowing operators to safely test new features. Additionally, idle-sleep safety logic monitors system activity to determine when an instance may safely pause or sleep without disrupting active workloads.

For details, see [Instance Settings, Feature Gates, and Idle Sleep](#6.5).

Sources: [server/src/__tests__/issues-goal-context-routes.test.ts:67-76]()

---

## 6.6 Activity Audit History

The activity audit history path captures critical mutations across the system, recording who performed an action, when it occurred, and the impacted entities. These records are queried and rendered independently for compliance and review. Audit history is strictly separated from transient run logs, diagnostic telemetry, and task deliverables.

For details, see [Activity Audit History](#6.6).

Sources: [server/src/__tests__/low-trust-red-team-routes.test.ts:10-11]()

---

