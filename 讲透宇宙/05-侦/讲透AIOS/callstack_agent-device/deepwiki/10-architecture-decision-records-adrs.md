<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 10 Architecture Decision Records (ADRs) · fetched 2026-11-16 -->

# Architecture Decision Records (ADRs)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunner.xcodeproj/project.pbxproj](apple/runner/AgentDeviceRunner/AgentDeviceRunner.xcodeproj/project.pbxproj)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunner/Info.plist](apple/runner/AgentDeviceRunner/AgentDeviceRunner/Info.plist)
- [docs/adr/0001-provider-first-integration-scenarios.md](docs/adr/0001-provider-first-integration-scenarios.md)
- [docs/adr/0002-persistent-platform-helper-sessions.md](docs/adr/0002-persistent-platform-helper-sessions.md)
- [docs/adr/0003-daemon-command-registry.md](docs/adr/0003-daemon-command-registry.md)
- [docs/adr/0005-ios-runner-interaction-lifecycle.md](docs/adr/0005-ios-runner-interaction-lifecycle.md)
- [docs/adr/0006-daemon-rpc-protocol-version.md](docs/adr/0006-daemon-rpc-protocol-version.md)
- [docs/adr/0007-remote-device-leases.md](docs/adr/0007-remote-device-leases.md)
- [docs/adr/0008-command-descriptor-registry.md](docs/adr/0008-command-descriptor-registry.md)
- [docs/adr/0009-apple-platform-consolidation.md](docs/adr/0009-apple-platform-consolidation.md)
- [docs/adr/0010-error-system.md](docs/adr/0010-error-system.md)
- [docs/adr/0011-interaction-guarantee-contract.md](docs/adr/0011-interaction-guarantee-contract.md)
- [docs/adr/0012-interactive-replay.md](docs/adr/0012-interactive-replay.md)
- [docs/adr/0014-session-ref-frame-lifetime.md](docs/adr/0014-session-ref-frame-lifetime.md)
- [docs/adr/0016-active-session-script-publication.md](docs/adr/0016-active-session-script-publication.md)
- [docs/adr/0017-parameterized-recorded-inputs.md](docs/adr/0017-parameterized-recorded-inputs.md)
- [docs/adr/0018-unified-event-journal.md](docs/adr/0018-unified-event-journal.md)
- [docs/adr/0019-request-bound-platform-runtime.md](docs/adr/0019-request-bound-platform-runtime.md)
- [docs/adr/0020-composable-recorded-fragments.md](docs/adr/0020-composable-recorded-fragments.md)
- [docs/adr/0021-simlock-leased-devices.md](docs/adr/0021-simlock-leased-devices.md)
- [docs/adr/0022-daemon-platform-runtime-coupling.md](docs/adr/0022-daemon-platform-runtime-coupling.md)
- [docs/adr/0023-end-state-hop-trace.md](docs/adr/0023-end-state-hop-trace.md)
- [docs/adr/0024-screen-recording-provable-signal.md](docs/adr/0024-screen-recording-provable-signal.md)
- [docs/adr/0025-foldable-apple-panels.md](docs/adr/0025-foldable-apple-panels.md)
- [docs/adr/0026-scroll-clip-authority.md](docs/adr/0026-scroll-clip-authority.md)
- [docs/adr/0027-descriptor-root-vs-eager-closure-budget.md](docs/adr/0027-descriptor-root-vs-eager-closure-budget.md)
- [docs/adr/0028-capability-family-cell-vocabulary.md](docs/adr/0028-capability-family-cell-vocabulary.md)
- [docs/adr/0029-daemon-policy.md](docs/adr/0029-daemon-policy.md)
- [docs/adr/0030-process-lock-exclusion.md](docs/adr/0030-process-lock-exclusion.md)
- [docs/adr/0031-macos-native-app-backend.md](docs/adr/0031-macos-native-app-backend.md)
- [docs/adr/0032-layering-graph-engine.md](docs/adr/0032-layering-graph-engine.md)
- [docs/adr/0033-collocation-decision-table.md](docs/adr/0033-collocation-decision-table.md)
- [docs/adr/README.md](docs/adr/README.md)
- [docs/agents/device-verification.md](docs/agents/device-verification.md)
- [docs/dependency-graph-findings.md](docs/dependency-graph-findings.md)
- [packages/command-registry/src/batch-policy.ts](packages/command-registry/src/batch-policy.ts)
- [packages/command-registry/src/command-result.ts](packages/command-registry/src/command-result.ts)
- [packages/command-registry/src/owner-files.ts](packages/command-registry/src/owner-files.ts)
- [packages/command-registry/src/registry.ts](packages/command-registry/src/registry.ts)
- [test/integration/provider-scenarios/active-session-script-publication.test.ts](test/integration/provider-scenarios/active-session-script-publication.test.ts)

</details>



This page summarizes the core architectural decisions that govern the `agent-device` codebase, located under `docs/adr/`. These decisions ensure consistency across the daemon, CLI, client SDK, and multiple platform implementations (iOS, Android, Linux, Web, macOS, and foldables).

---

## 1. Provider-First Integration (ADR 0001)

The system prioritizes integration testing through a "Provider-First" approach. Instead of mocking individual internal functions, tests exercise the system by providing a mock `PlatformProvider`. This ensures that the HTTP contract, request routing, and session lifecycle are validated against real-world scenarios.

*   **Implementation**: Scenarios are defined in `src/daemon/__tests__/scenarios/` and use a transcript-based validation [docs/adr/README.md:5-5]().
*   **Data Flow**: `DaemonRequest` → `RequestRouter` → `PlatformProvider` (Mocked) → `Transcript`.

Sources: [docs/adr/README.md:5-5](), [docs/adr/0001-provider-first-integration-scenarios.md:1-5]()

---

## 2. Persistent Platform Helper Sessions (ADR 0002)

To minimize latency, platform helpers (like the iOS XCUITest runner or Android snapshot APK) are kept alive across multiple commands within a session.

*   **Key Class**: `RunnerSession` manages the lifecycle of the background test runner process [docs/adr/README.md:9-9]().
*   **Behavior**: The daemon checks if a helper is already "warm" before attempting a cold boot [docs/adr/README.md:9-9]().

Sources: [docs/adr/README.md:9-9](), [docs/adr/0002-persistent-platform-helper-sessions.md:1-5]()

---

## 3. Daemon Command Registry (ADR 0003)

ADR 0003 redirects to ADR 0008 for the daemon facet, predicates, and request-policy traits [docs/adr/README.md:7-7](). The daemon uses a centralized command registry to define how commands are routed and what policies apply.

Sources: [docs/adr/README.md:7-7](), [docs/adr/0003-daemon-command-registry.md:1-2]()

---

## 4. iOS Snapshot Backend Strategy (ADR 0004)

iOS snapshots use a multi-tiered fallback strategy to ensure reliability even when the accessibility (AX) server is slow or unresponsive [docs/adr/README.md:8-8]().

| Tier | Method | Implementation |
| :--- | :--- | :--- |
| 1 | Recursive Tree | Standard XCUITest `element.snapshot()` |
| 2 | Query Sweep | Iterative attribute collection for missing nodes |
| 3 | Private AX | Direct `AXUIElement` access via helper |

Sources: [docs/adr/README.md:8-8](), [docs/adr/0004-ios-snapshot-backend-strategy.md:1-5]()

---

## 5. iOS Runner Interaction Lifecycle (ADR 0005)

This ADR established the "Coordinate-First" activation model for iOS [docs/adr/README.md:9-9](). Instead of calling `XCUIElement.tap()`, which can fail if the element disappears during navigation, the runner resolves the element's frame and performs a coordinate-based tap at the center point.

*   **Preflight**: A short `uptime` probe is sent to the runner before commands to ensure it hasn't crashed [docs/adr/0005-ios-runner-interaction-lifecycle.md:45-48]().
*   **Optimization**: Preflights are skipped for "hot" interaction loops if a successful mutation occurred within the last 5 seconds [docs/adr/0005-ios-runner-interaction-lifecycle.md:50-61]().

Sources: [docs/adr/README.md:9-9](), [docs/adr/0005-ios-runner-interaction-lifecycle.md:40-65]()

---

## 6. Daemon RPC Protocol Version (ADR 0006)

The daemon communicates with clients via a versioned JSON-RPC protocol over HTTP. This ensures that remote daemon HTTP/JSON-RPC compatibility is preserved across CLI and server upgrades [docs/adr/README.md:10-10]().

Sources: [docs/adr/README.md:10-10](), [docs/adr/0006-daemon-rpc-protocol-version.md:1-5]()

---

## 7. Remote Device Leases (ADR 0007)

To support multi-tenant environments, the daemon implements a `LeaseRegistry` [docs/adr/README.md:11-11](). Devices must be allocated a lease before a session can be opened to enforce tenancy and provider-owned device isolation [docs/adr/README.md:11-11]().

Sources: [docs/adr/README.md:11-11](), [docs/adr/0007-remote-device-leases.md:1-5]()

---

## 8. Command Descriptor Registry (ADR 0008)

This ADR addresses command metadata consistency by consolidating declarations into a single source of truth (`packages/command-registry/src/registry.ts`) [docs/adr/README.md:12-12](), [packages/command-registry/src/registry.ts:1-29]().

### Command Metadata Derivation Bridge
```mermaid
graph TD
    Registry["\"packages/command-registry/src/registry.ts\""] -->|deriveDaemonCommandDescriptors| DCR["\"packages/daemon/src/core/daemon-command-registry.ts\""]
    Registry -->|deriveStructuredBatchCommandNames| BATCH["\"packages/command-registry/src/batch-policy.ts\""]
    Registry -->|readDeclaredPlatformExecution| EXEC["\"packages/command-registry/src/platform-execution-entry.ts\""]

    subgraph "Code Entity Space"
        Registry
        DCR
        BATCH
        EXEC
    end
```

Sources: [docs/adr/README.md:12-12](), [packages/command-registry/src/registry.ts:1-40](), [docs/adr/0008-command-descriptor-registry.md:23-32]()

---

## 9. Apple Platform Consolidation (ADR 0009)

This decision consolidated `ios` and `macos` platforms into a unified `apple` platform engine, utilizing an `AppleOS` discriminant (`ios | ipados | tvos | watchos | visionos | macos`) [docs/adr/0009-apple-platform-consolidation.md:52-55]().

### Apple Platform Hierarchy
```mermaid
graph TD
    subgraph "Apple Platform Engine"
        Core["\"packages/platform-apple/src/core\""]
        OS_iOS["\"packages/platform-apple/src/os/ios\""]
        OS_macOS["\"packages/platform-apple/src/os/macos\""]
        OS_tvOS["\"packages/platform-apple/src/os/tvos\""]
    end

    Core --> OS_iOS
    Core --> OS_macOS
    Core --> OS_tvOS
```

Sources: [docs/adr/0009-apple-platform-consolidation.md:50-60](), [docs/adr/README.md:13-13]()

---

## 10. Error System Conventions (ADR 0010)

Defines standard error codes, helpful context messages, `normalizeError`, and typed error signals across daemon and client responses [docs/adr/README.md:14-14]().

Sources: [docs/adr/README.md:14-14](), [docs/adr/0010-error-system.md:1-5]()

---

## 11. Interaction Guarantee Contract (ADR 0011)

Establishes the path × guarantee matrix (`packages/contracts/src/interaction-guarantees.ts`), enforcing completeness across dispatches like `runtime-selector`, `native-ref`, and `coordinate` taps [docs/adr/0011-interaction-guarantee-contract.md:71-75]().

Sources: [docs/adr/README.md:15-15](), [docs/adr/0011-interaction-guarantee-contract.md:1-15]()

---

## 12. Interactive Replay & Repair (ADR 0012)

Replaces silent `--update` rewriting with bounded ranked suggestions inside divergence reports [docs/adr/0012-interactive-replay.md:24-28](). Introduces target identity verification (`target-v1`), structured `REPLAY_DIVERGENCE` errors, and agent-supervised transaction repair (`replay --save-script`) [docs/adr/0012-interactive-replay.md:41-86]().

Sources: [docs/adr/README.md:16-16](), [docs/adr/0012-interactive-replay.md:18-86]()

---

## 13. Unified Gesture Plans (ADR 0013)

Defines contact topology, multi-touch geometry, native pointer injection, and two-finger pan mechanics under a unified gesture API routing system [docs/adr/README.md:17-17]().

Sources: [docs/adr/README.md:17-17](), [docs/adr/0013-unified-gesture-plans.md:1-5]()

---

## 14. Session Ref-Frame Lifetime (ADR 0014)

Separates operational observations (`session.snapshot`) from the authorized mutation ref frame (`refsGeneration`), establishing explicit ref-frame expiration at the side-effect seam [docs/adr/0014-session-ref-frame-lifetime.md:21-39]().

Sources: [docs/adr/README.md:18-18](), [docs/adr/0014-session-ref-frame-lifetime.md:15-50]()

---

## 15. Direct Maestro Compatibility Engine (ADR 0015)

Parses and executes Maestro YAML flows directly within `packages/maestro`, maintaining conformance gates and gesture integration [docs/adr/README.md:19-19]().

Sources: [docs/adr/README.md:19-19](), [docs/adr/0015-direct-maestro-engine.md:1-5]()

---

## 16. Request-Bound Platform Runtime (ADR 0019)

Decouples daemon device-execution code from concrete platform dependencies, utilizing request-bound runtime facts, `RequestExecutionScope.bindDevice()`, and private `@agent-device/platform-*` packages [docs/adr/0019-request-bound-platform-runtime.md:39-55]().

Sources: [docs/adr/README.md:23-23](), [docs/adr/0019-request-bound-platform-runtime.md:37-70]()

---

## 17. Foldable Apple Panels (ADR 0025)

Establishes CoreDevice display info as the sole screen authority for multi-panel Apple devices (such as iPhone Duo), distinguishing outer and inner panels, preventing black-panel default captures, and governing hinge pose control [docs/adr/0025-foldable-apple-panels.md:10-18]().

Sources: [docs/adr/README.md:29-29](), [docs/adr/0025-foldable-apple-panels.md:19-36]()

---

## 18. Scroll Clip Authority (ADR 0026)

Governs iOS scroll indicators and visible bands using parent-edge ownership instead of ancestor traversal, and defines permitted node removal from interactive snapshots [docs/adr/README.md:30-30]().

Sources: [docs/adr/README.md:30-30](), [docs/adr/0026-scroll-clip-authority.md:1-5]()

---

## 19. Layering Graph Engine (ADR 0032)

Replaces custom layering checks with graph rules and dependency-cruiser boundaries to enforce package isolation and prevent architectural regressions [docs/adr/README.md:36-36]().

Sources: [docs/adr/README.md:36-36](), [docs/adr/0032-layering-graph-engine.md:1-5]()

---

## 20. Provider Plugin Registry (ADR 0034)

Defines the `agent-device/plugins` contract for provider plugins, managing plugin manifests, credential fingerprinting, duplicate provider IDs, and daemon inventory integration via `daemon status` [docs/adr/README.md:38-38]().

Sources: [docs/adr/README.md:38-38](), [docs/adr/0034-provider-plugin-registry.md:1-5]()

---

