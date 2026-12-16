<!-- source: DeepWiki mcp.deepwiki.com · repo openai/codex-security · page 3 TypeScript SDK · fetched 2026-11-22 -->

# TypeScript SDK

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.md](README.md)
- [docs/scanner-imports/continuum.md](docs/scanner-imports/continuum.md)
- [docs/scanner-imports/workbench.md](docs/scanner-imports/workbench.md)
- [sdk/typescript/README.md](sdk/typescript/README.md)
- [sdk/typescript/docs/cli.md](sdk/typescript/docs/cli.md)
- [sdk/typescript/docs/sdk.md](sdk/typescript/docs/sdk.md)
- [sdk/typescript/scripts/check-package.mjs](sdk/typescript/scripts/check-package.mjs)
- [sdk/typescript/src/api.ts](sdk/typescript/src/api.ts)
- [sdk/typescript/src/cli.ts](sdk/typescript/src/cli.ts)
- [sdk/typescript/src/continuum-findings.ts](sdk/typescript/src/continuum-findings.ts)
- [sdk/typescript/src/errors.ts](sdk/typescript/src/errors.ts)
- [sdk/typescript/src/external-import-contract.ts](sdk/typescript/src/external-import-contract.ts)
- [sdk/typescript/src/security-policy-cli.ts](sdk/typescript/src/security-policy-cli.ts)
- [sdk/typescript/src/stored-finding-projection.ts](sdk/typescript/src/stored-finding-projection.ts)
- [sdk/typescript/src/version.ts](sdk/typescript/src/version.ts)
- [sdk/typescript/tests-ts/api.test.ts](sdk/typescript/tests-ts/api.test.ts)
- [sdk/typescript/tests-ts/cli-authentication.test.ts](sdk/typescript/tests-ts/cli-authentication.test.ts)
- [sdk/typescript/tests-ts/cli-patch.test.ts](sdk/typescript/tests-ts/cli-patch.test.ts)
- [sdk/typescript/tests-ts/cli-skills.test.ts](sdk/typescript/tests-ts/cli-skills.test.ts)
- [sdk/typescript/tests-ts/cli-verify-fix.test.ts](sdk/typescript/tests-ts/cli-verify-fix.test.ts)
- [sdk/typescript/tests-ts/cli.test.ts](sdk/typescript/tests-ts/cli.test.ts)
- [sdk/typescript/tests-ts/continuum-findings.test.ts](sdk/typescript/tests-ts/continuum-findings.test.ts)
- [sdk/typescript/tests-ts/errors.test.ts](sdk/typescript/tests-ts/errors.test.ts)
- [sdk/typescript/tests-ts/package-tar-listing.test.ts](sdk/typescript/tests-ts/package-tar-listing.test.ts)
- [sdk/typescript/tests-ts/update-notice.test.ts](sdk/typescript/tests-ts/update-notice.test.ts)

</details>



The `@openai/codex-security` SDK provides a high-level TypeScript API for orchestrating security scans. It manages the lifecycle of the bundled Python plugin, handles authentication, tracks scan costs in real-time, and enforces security boundaries for scan artifacts. The SDK is designed to be used both by the official CLI and as a library for custom integrations.

Sources: [sdk/typescript/src/api.ts:210-242](), [sdk/typescript/README.md:1-67]()

---

### Core Architecture

The SDK is centered around the `CodexSecurity` class [sdk/typescript/src/api.ts:210-210](), which acts as the primary entry point for all operations. It bridges the gap between the high-level scan requests and the underlying `Codex` agentic runtime.

The following diagram illustrates the relationship between the SDK's public API surface and the internal execution entities.

**SDK to Code Entity Mapping**
```mermaid
graph TD
    subgraph "Natural Language Space"
        User["User Application / CLI"]
        ScanRequest["Scan Request"]
        ScanResult["Scan Result"]
    end

    subgraph "Code Entity Space (TypeScript SDK)"
        CS["CodexSecurity Class"]
        SO["ScanOptions Interface"]
        RT["runtime.ts (Plugin Bootstrap)"]
        CT["ScanCostTracker"]
        WS["ScanWorkerStatus"]
    end

    subgraph "Execution Space"
        BP["_bundled_plugin (Python)"]
        CA["Codex Agent Runtime"]
    end

    User -->|instantiates| CS
    User -->|provides| SO
    CS -->|calls run()| RT
    RT -->|launches| BP
    CS -->|monitors| CT
    CS -->|emits| WS
    BP -->|executes via| CA
    CS -->|returns| ScanResult
```
Sources: [sdk/typescript/src/api.ts:210-242](), [sdk/typescript/src/runtime.ts:50-69](), [sdk/typescript/src/cost.ts:22-22](), [sdk/typescript/src/worker-progress.ts:45-47]()

---

### Main API Surface and Exports

The SDK exports a set of core classes, types, and functions from its entry point. For details on the primary orchestrator, see [CodexSecurity Class and Scan Lifecycle](#3.1).

- **`CodexSecurity`**: Main orchestrator class for scans, preflight checks, and authentication management.
- **`ScanOptions`**: Configuration options for running scans, event hooks (`onActivity`, `onProgress`, `onCost`, `onMeasurement`), and modes.
- **`ScanResult`**: Container holding findings, coverage documents, metrics, and report paths.
- **`CodexLoginHandle`**: Manages active authentication sessions (API keys or ChatGPT credentials).
- **Error Hierarchy**: Standardized error classes extending `CodexSecurityError`.

Sources: [sdk/typescript/src/api.ts:1-241](), [sdk/typescript/src/errors.ts:1-58]()

---

### SDK Sub-Topics and Child Pages

The SDK's responsibilities are divided across several specialized modules, detailed in the child pages below:

- **CodexSecurity Class and Scan Lifecycle**: For details on the constructor, `run()`, `preflight()`, `close()`, event hooks, and scan recovery/resume, see [CodexSecurity Class and Scan Lifecycle](#3.1).
- **Runtime, Credential Home, and Plugin Bootstrap**: For details on credential home preparation, strict permission enforcement (POSIX 0700 and Windows DACL/ACL inspection), locks, plugin bootstrap, and Python interpreter probing, see [Runtime, Credential Home, and Plugin Bootstrap](#3.2).
- **Scan Targets and Configuration**: For details on `ScanTarget` types, `normalizeTarget`, scan modes, deep scan settings, configuration merging, and the knowledge base feature, see [Scan Targets and Configuration](#3.3).
- **Cost Tracking and Budgets**: For details on `ScanCostTracker`, token aggregation, pricing contexts, estimation, batch cost pools, budget-increase prompts, and `ScanCostLimitExceededError`, see [Cost Tracking and Budgets](#3.4).
- **Authentication and Credentials**: For details on ChatGPT login, device code flow, API keys, AWS Bedrock and command providers, and credential storage isolation, see [Authentication and Credentials](#3.5).
- **Data Models and the Scan Contract**: For details on canonical JSON schemas (`ScanManifest`, `FindingsDocument`, `CoverageDocument`), finding fields, sealing, fingerprints, and size limits, see [Data Models and the Scan Contract](#3.6).
- **Severity Classification and Security Policy**: For details on severity rubric classification, severity stores, review records, and `SECURITY.md` policy generation, see [Severity Classification and Security Policy](#3.7).
- **Deduplication and Finding Workflows**: For details on the deduplication subsystem, review records, prompts, host protocols, and finding state machines, see [Deduplication and Finding Workflows](#3.8).

Sources: [sdk/typescript/src/api.ts:1-241](), [sdk/typescript/src/errors.ts:1-58]()

---

### Monitoring and Cost Control

Because scans utilize LLMs, the SDK provides robust mechanisms to track and limit costs. The `ScanCostTracker` polls session logs to aggregate token usage across all agent threads.

**Scan Execution Flow**
```mermaid
sequenceDiagram
    participant App as "User Application"
    participant SDK as "CodexSecurity"
    participant RT as "Runtime/Plugin"
    participant CT as "ScanCostTracker"

    App->>SDK: run(repository, options)
    SDK->>SDK: preflight()
    SDK->>RT: bootstrapPlugin()
    RT-->>SDK: Plugin Ready
    SDK->>CT: start tracking
    loop Scan Progress
        RT->>SDK: ScanEvent (token_count)
        SDK->>CT: update cost
        CT-->>App: onCost(ScanCost)
        SDK-->>App: onWorkerStatus(ScanWorkerStatus)
    end
    RT->>SDK: Scan Complete
    SDK->>App: ScanResult
```
Sources: [sdk/typescript/src/api.ts:237-330](), [sdk/typescript/src/cost.ts:22-22](), [sdk/typescript/src/worker-progress.ts:45-47]()

For details, see [Cost Tracking and Budgets](#3.4).

---

### Error Hierarchy

All SDK errors inherit from `CodexSecurityError` [sdk/typescript/src/errors.ts:4-9](). The error hierarchy allows for precise handling of common failure modes:

*   `AuthenticationRequiredError`: Triggered when no valid credentials are found [sdk/typescript/src/errors.ts:1-20]().
*   `ScanCostLimitExceededError`: Raised if the estimated USD cost exceeds the user-defined `maxCostUsd` [sdk/typescript/src/errors.ts:41-41]().
*   `OutputInsideProtectedRootError`: A security guard preventing artifacts from being written into the source repository [sdk/typescript/src/errors.ts:19-19]().
*   `PluginPythonUnavailableError`: Raised if a valid Python interpreter cannot be found during bootstrap [sdk/typescript/src/errors.ts:25-35]().

Sources: [sdk/typescript/src/errors.ts:1-58]()

---

### Versioning and Update Notices

The SDK package (`@openai/codex-security`) maintains strict semantic versioning rules prior to `1.0`, where minor releases may change public APIs. Interactive update notices and background checks monitor the public npm registry, honoring environment variables such as `CODEX_SECURITY_NO_UPDATE_NOTICE=1` to disable notification banners.

Sources: [sdk/typescript/README.md:22-31](), [sdk/typescript/docs/cli.md:43-62]()

---

