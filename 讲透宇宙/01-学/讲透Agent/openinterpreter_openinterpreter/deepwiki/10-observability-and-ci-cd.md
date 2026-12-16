<!-- source: DeepWiki mcp.deepwiki.com · repo openinterpreter/openinterpreter · page 10 Observability and CI/CD · fetched 2026-11-13 -->

# Observability and CI/CD

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.bazelrc](.bazelrc)
- [.github/actions/linux-code-sign/action.yml](.github/actions/linux-code-sign/action.yml)
- [.github/actions/windows-code-sign/action.yml](.github/actions/windows-code-sign/action.yml)
- [.github/scripts/run-bazel-ci.sh](.github/scripts/run-bazel-ci.sh)
- [.github/scripts/run-bazel-query-ci.sh](.github/scripts/run-bazel-query-ci.sh)
- [.github/scripts/run_bazel_with_buildbuddy.py](.github/scripts/run_bazel_with_buildbuddy.py)
- [.github/scripts/rusty_v8_bazel.py](.github/scripts/rusty_v8_bazel.py)
- [.github/scripts/test_run_bazel_with_buildbuddy.py](.github/scripts/test_run_bazel_with_buildbuddy.py)
- [.github/scripts/test_rusty_v8_bazel.py](.github/scripts/test_rusty_v8_bazel.py)
- [.github/workflows/bazel.yml](.github/workflows/bazel.yml)
- [.github/workflows/blob-size-policy.yml](.github/workflows/blob-size-policy.yml)
- [.github/workflows/cargo-deny.yml](.github/workflows/cargo-deny.yml)
- [.github/workflows/codespell.yml](.github/workflows/codespell.yml)
- [.github/workflows/rust-ci-full.yml](.github/workflows/rust-ci-full.yml)
- [.github/workflows/rust-ci.yml](.github/workflows/rust-ci.yml)
- [.github/workflows/rust-release.yml](.github/workflows/rust-release.yml)
- [.github/workflows/rusty-v8-release.yml](.github/workflows/rusty-v8-release.yml)
- [.github/workflows/sdk.yml](.github/workflows/sdk.yml)
- [.github/workflows/v8-canary.yml](.github/workflows/v8-canary.yml)
- [codex-rs/core/src/turn_timing.rs](codex-rs/core/src/turn_timing.rs)
- [codex-rs/core/src/util.rs](codex-rs/core/src/util.rs)
- [codex-rs/core/src/util_tests.rs](codex-rs/core/src/util_tests.rs)
- [codex-rs/core/tests/suite/codex_delegate.rs](codex-rs/core/tests/suite/codex_delegate.rs)
- [codex-rs/core/tests/suite/otel.rs](codex-rs/core/tests/suite/otel.rs)
- [codex-rs/docs/bazel.md](codex-rs/docs/bazel.md)
- [codex-rs/otel/src/events/session_telemetry.rs](codex-rs/otel/src/events/session_telemetry.rs)
- [codex-rs/otel/src/metrics/names.rs](codex-rs/otel/src/metrics/names.rs)
- [codex-rs/otel/src/metrics/runtime_metrics.rs](codex-rs/otel/src/metrics/runtime_metrics.rs)
- [codex-rs/otel/tests/suite/otel_export_routing_policy.rs](codex-rs/otel/tests/suite/otel_export_routing_policy.rs)
- [codex-rs/otel/tests/suite/runtime_summary.rs](codex-rs/otel/tests/suite/runtime_summary.rs)
- [scripts/list-bazel-clippy-targets.sh](scripts/list-bazel-clippy-targets.sh)

</details>



This section provides a high-level overview of how Open Interpreter monitors its internal state and ensures software quality through automated pipelines. The system balances detailed telemetry for debugging and analytics with a robust CI/CD infrastructure that handles multi-platform builds and complex dependency management (including V8 and sandboxing tools).

## 10.1 OpenTelemetry and Analytics

The observability stack is centered around the `codex-otel` crate, which provides a unified interface for metrics, traces, and logs using the OpenTelemetry (OTEL) standard. This subsystem allows the agent to export session-level telemetry, performance benchmarks, and runtime health data to various backends.

Key components include:
*   **SessionTelemetry**: The primary interface for recording events, metrics, and spans within a conversation session [codex-rs/otel/src/events/session_telemetry.rs:106-110](). It carries metadata such as `ThreadId`, `model`, and `auth_mode` [codex-rs/otel/src/events/session_telemetry.rs:87-103]().
*   **Metrics & Timers**: The system tracks a wide array of performance indicators, including `TOOL_CALL_DURATION_METRIC`, `TURN_TTFT_DURATION_METRIC` (Time to First Token), and `API_CALL_COUNT_METRIC` [codex-rs/otel/src/metrics/names.rs:1-30]().
*   **Analytics Client**: Integrates with the core session lifecycle to track goal progression (`GOAL_CREATED_METRIC`, `GOAL_COMPLETED_METRIC`) and token usage [codex-rs/otel/src/metrics/names.rs:35-42]().
*   **Exporters**: Supports OTLP export for traces and metrics, enabling integration with observability platforms like Honeycomb or Jaeger [codex-rs/otel/src/events/session_telemetry.rs:49-51]().

For detailed implementation details on telemetry events and OTLP export, see **[OpenTelemetry and Analytics](#10.1)**.

### Telemetry Initialization Flow

The following diagram illustrates how the core engine initializes the observability layer using the system configuration and records session-specific data.

**Telemetry Setup Architecture**
```mermaid
graph TD
    subgraph "Core Space"
        CONFIG["Config (codex-rs/core)"]
        SESSION["Session (codex-rs/core)"]
    end

    subgraph "OTEL Space (codex-otel)"
        ST["SessionTelemetry (session_telemetry.rs)"]
        METRICS["Metrics Names (metrics/names.rs)"]
        TIMER["Timer (metrics/timer.rs)"]
    end

    CONFIG -->|Provides Metadata| ST
    SESSION -->|Starts| TIMER
    TIMER -->|Records to| ST
    ST -->|Uses Keys from| METRICS
    
    ST -.->|"OTLP Export"| Remote["OTEL Collector"]
```
**Sources:** [codex-rs/otel/src/events/session_telemetry.rs:87-110](), [codex-rs/otel/src/metrics/names.rs:1-60](), [codex-rs/core/tests/suite/otel.rs:115-180]()

---

## 10.2 CI/CD Workflows and Release Pipeline

Open Interpreter employs a sophisticated GitHub Actions architecture to manage its monorepo, covering Rust core logic, TypeScript SDKs, and platform-specific sandboxing utilities.

The pipeline is split into several functional areas:
*   **Pull Request Checks (`rust-ci.yml`)**: A "fast-signal" workflow that uses a `changed` job to detect modifications in `codex-rs/` or `.github/` and runs only relevant jobs like `cargo fmt`, `cargo shear`, and lints [.github/workflows/rust-ci.yml:12-53]().
*   **Bazel CI (`bazel.yml`)**: Uses Bazel for reproducible builds and tests across a matrix of OS targets (macOS, Linux GNU/musl, Windows). It leverages BuildBuddy for remote execution and caching [.github/workflows/bazel.yml:22-44](), [.bazelrc:54-62]().
*   **Release Pipeline (`rust-release.yml`)**: Orchestrates multi-platform binary builds for targets like `aarch64-apple-darwin` and `x86_64-unknown-linux-musl` [.github/workflows/rust-release.yml:93-100](). It handles version validation against `codex-rs/Cargo.toml` [.github/workflows/rust-release.yml:65-80]().
*   **SDK & Integration (`sdk.yml`)**: Validates the Python SDK using `uv` and the TypeScript SDK via `pnpm`, running integration tests against a Bazel-built `codex` binary [.github/workflows/sdk.yml:18-39](), [.github/workflows/sdk.yml:84-101]().
*   **V8 Canary (`v8-canary.yml`)**: A specialized workflow that monitors for changes requiring a V8 rebuild, ensuring compatibility across different pointer compression and sandbox variants [.github/workflows/v8-canary.yml:85-114]().

For details on build targets, code signing, and the Bazel-based CI wrappers, see **[CI/CD Workflows and Release Pipeline](#10.2)**.

### Build and Release Dispatch

This diagram bridges the high-level workflow triggers to the specific build entities and scripts used to manage the pipeline.

**CI/CD Entity Mapping**
```mermaid
graph LR
    subgraph "GitHub Actions Triggers"
        TAG["rust-v* Tag"]
        PR["Pull Request"]
        DISPATCH["workflow_dispatch"]
    end

    subgraph "Workflow Scripts"
        RB_CI["run-bazel-ci.sh"]
        RB_BB["run_bazel_with_buildbuddy.py"]
        LINT["argument-comment-lint"]
    end

    subgraph "Build Artifacts"
        BIN_CORE["codex binary (//codex-rs/cli:codex)"]
        SDK_TS["@openai/codex-sdk (sdk/typescript)"]
        SDK_PY["openai-codex (sdk/python)"]
    end

    TAG --> RELEASE["rust-release.yml"]
    PR --> CI_FAST["rust-ci.yml"]
    DISPATCH --> BAZEL_CI["bazel.yml"]
    
    BAZEL_CI --> RB_CI
    RB_CI --> RB_BB
    RB_BB --> BIN_CORE
    RELEASE --> BIN_CORE
    CI_FAST --> LINT
    BAZEL_CI --> SDK_TS
```
**Sources:** [.github/workflows/rust-release.yml:18-21](), [.github/workflows/bazel.yml:77-107](), [.github/scripts/run-bazel-ci.sh:54-61](), [.github/workflows/sdk.yml:94-101]()

### Pipeline Summary Table

| Workflow | File | Responsibility |
| :--- | :--- | :--- |
| **Rust CI** | `rust-ci.yml` | Fast PR signal: format, benchmarks, and path-aware lints [.github/workflows/rust-ci.yml:65-115](). |
| **Bazel** | `bazel.yml` | Comprehensive testing matrix with remote execution (RBE) [.github/workflows/bazel.yml:15-44](). |
| **Release** | `rust-release.yml` | Production binary compilation for 6+ platform targets [.github/workflows/rust-release.yml:93-100](). |
| **SDK** | `sdk.yml` | Validates TypeScript and Python SDKs against core binary [.github/workflows/sdk.yml:1-12](). |
| **V8 Canary** | `v8-canary.yml` | Specialized V8 variant testing (ptrcomp, sandbox) [.github/workflows/v8-canary.yml:85-142](). |
| **Blob Policy** | `blob-size-policy.yml` | Enforces git repository size constraints [.github/workflows/blob-size-policy.yml:1-10](). |

**Sources:** [.github/workflows/rust-ci.yml:1-52](), [.github/workflows/bazel.yml:1-12](), [.github/workflows/rust-release.yml:1-15](), [.github/workflows/sdk.yml:1-5]()

---

