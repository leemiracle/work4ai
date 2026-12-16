<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · extra page iOS XCTest Runner · fetched 2026-11-16 -->

# iOS XCTest Runner

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunner/AgentDeviceRunnerApp.m](apple/runner/AgentDeviceRunner/AgentDeviceRunner/AgentDeviceRunnerApp.m)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAppScreenCapture.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerAppScreenCapture.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedGesture.h](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedGesture.h)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedGesture.m](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedGesture.m)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedTextEntry.h](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedTextEntry.h)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedTextEntry.m](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerSynthesizedTextEntry.m)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+GestureExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+GestureExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Keyboard.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Keyboard.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Navigation.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Navigation.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+ScrollDragExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+ScrollDragExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SequenceExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SequenceExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedCommitDeadline.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedCommitDeadline.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedGesturePolicy.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedGesturePolicy.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedInteraction.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedInteraction.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntry.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntry.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntryFocus.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntryFocus.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntryReadiness.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntryReadiness.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextInputProbe.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextInputProbe.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextTyping.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextTyping.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TypeExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TypeExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerXCTestEventBridge.h](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerXCTestEventBridge.h)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerXCTestEventBridge.m](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerXCTestEventBridge.m)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CommandExecutionTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CommandExecutionTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CoordinateTextEntryTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+CoordinateTextEntryTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+InteractionTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+InteractionTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+NavigationTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+NavigationTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SequenceExecutionTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SequenceExecutionTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedCommitDeadlineTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedCommitDeadlineTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedGesturePolicyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedGesturePolicyTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedTextEntryTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SynthesizedTextEntryTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextEntryLatencyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextEntryLatencyTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextEntryPolicyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextEntryPolicyTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextInputProbeTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextInputProbeTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextTypingTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TextTypingTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+XCTestEventBridgeTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+XCTestEventBridgeTests.swift)
- [docs/evidence/ios-e2e-engine-pr1236-2026-10-19.md](docs/evidence/ios-e2e-engine-pr1236-2026-10-19.md)
- [docs/evidence/ios-fill-clear-latency-2026-10-19.json](docs/evidence/ios-fill-clear-latency-2026-10-19.json)
- [docs/evidence/ios-other-paths-latency-2026-10-19.json](docs/evidence/ios-other-paths-latency-2026-10-19.json)
- [docs/evidence/ios-other-paths-latency-2026-10-19.md](docs/evidence/ios-other-paths-latency-2026-10-19.md)
- [docs/evidence/ios-text-daemon-latency-2026-10-19.json](docs/evidence/ios-text-daemon-latency-2026-10-19.json)
- [docs/evidence/ios-text-daemon-latency-2026-10-19.md](docs/evidence/ios-text-daemon-latency-2026-10-19.md)
- [packages/capture-kit/src/png-worker-client-unavailable.test.ts](packages/capture-kit/src/png-worker-client-unavailable.test.ts)
- [packages/capture-kit/src/png-worker-client.test.ts](packages/capture-kit/src/png-worker-client.test.ts)
- [packages/capture-kit/src/png-worker-client.ts](packages/capture-kit/src/png-worker-client.ts)
- [packages/capture-kit/src/png-worker.test.ts](packages/capture-kit/src/png-worker.test.ts)
- [packages/capture-kit/src/png-worker.ts](packages/capture-kit/src/png-worker.ts)
- [packages/platform-apple/src/core/runner-host.ts](packages/platform-apple/src/core/runner-host.ts)
- [packages/platform-apple/src/core/runner-owner-state.ts](packages/platform-apple/src/core/runner-owner-state.ts)
- [packages/platform-apple/src/runner-owner-facade.ts](packages/platform-apple/src/runner-owner-facade.ts)
- [packages/platform-apple/src/runner/__tests__/apple-toolchain-fixtures.ts](packages/platform-apple/src/runner/__tests__/apple-toolchain-fixtures.ts)
- [packages/platform-apple/src/runner/__tests__/runner-adoption.test.ts](packages/platform-apple/src/runner/__tests__/runner-adoption.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-artifact-env.test.ts](packages/platform-apple/src/runner/__tests__/runner-artifact-env.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-artifact-phase-budget.test.ts](packages/platform-apple/src/runner/__tests__/runner-artifact-phase-budget.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-artifact-start-admission.test.ts](packages/platform-apple/src/runner/__tests__/runner-artifact-start-admission.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-cache-metadata.test.ts](packages/platform-apple/src/runner/__tests__/runner-cache-metadata.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-cache-retention.test.ts](packages/platform-apple/src/runner/__tests__/runner-cache-retention.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-cache.test.ts](packages/platform-apple/src/runner/__tests__/runner-cache.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-client-prewarm.test.ts](packages/platform-apple/src/runner/__tests__/runner-client-prewarm.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-client.test.ts](packages/platform-apple/src/runner/__tests__/runner-client.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-command-recovery.test.ts](packages/platform-apple/src/runner/__tests__/runner-command-recovery.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-command-traits.test.ts](packages/platform-apple/src/runner/__tests__/runner-command-traits.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-disposal.test.ts](packages/platform-apple/src/runner/__tests__/runner-disposal.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-lease-claim-takeover.test.ts](packages/platform-apple/src/runner/__tests__/runner-lease-claim-takeover.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-lifecycle-prepare-artifact.test.ts](packages/platform-apple/src/runner/__tests__/runner-lifecycle-prepare-artifact.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-lifecycle-readiness-preflight.test.ts](packages/platform-apple/src/runner/__tests__/runner-lifecycle-readiness-preflight.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-session-fixtures.ts](packages/platform-apple/src/runner/__tests__/runner-session-fixtures.ts)
- [packages/platform-apple/src/runner/__tests__/runner-session-lifecycle.test.ts](packages/platform-apple/src/runner/__tests__/runner-session-lifecycle.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-session-types.test.ts](packages/platform-apple/src/runner/__tests__/runner-session-types.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-session.test.ts](packages/platform-apple/src/runner/__tests__/runner-session.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-source.test.ts](packages/platform-apple/src/runner/__tests__/runner-source.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-start-budget.test.ts](packages/platform-apple/src/runner/__tests__/runner-start-budget.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-startup-transport.test.ts](packages/platform-apple/src/runner/__tests__/runner-startup-transport.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-toolchain-probe.test.ts](packages/platform-apple/src/runner/__tests__/runner-toolchain-probe.test.ts)
- [packages/platform-apple/src/runner/__tests__/runner-xctestrun.test.ts](packages/platform-apple/src/runner/__tests__/runner-xctestrun.test.ts)
- [packages/platform-apple/src/runner/apple-runner-platform.ts](packages/platform-apple/src/runner/apple-runner-platform.ts)
- [packages/platform-apple/src/runner/host.ts](packages/platform-apple/src/runner/host.ts)
- [packages/platform-apple/src/runner/runner-adoption.ts](packages/platform-apple/src/runner/runner-adoption.ts)
- [packages/platform-apple/src/runner/runner-artifact-env.ts](packages/platform-apple/src/runner/runner-artifact-env.ts)
- [packages/platform-apple/src/runner/runner-artifact.ts](packages/platform-apple/src/runner/runner-artifact.ts)
- [packages/platform-apple/src/runner/runner-cache-metadata.ts](packages/platform-apple/src/runner/runner-cache-metadata.ts)
- [packages/platform-apple/src/runner/runner-cache.ts](packages/platform-apple/src/runner/runner-cache.ts)
- [packages/platform-apple/src/runner/runner-client.ts](packages/platform-apple/src/runner/runner-client.ts)
- [packages/platform-apple/src/runner/runner-command-recovery.ts](packages/platform-apple/src/runner/runner-command-recovery.ts)
- [packages/platform-apple/src/runner/runner-command-traits.ts](packages/platform-apple/src/runner/runner-command-traits.ts)
- [packages/platform-apple/src/runner/runner-disposal.ts](packages/platform-apple/src/runner/runner-disposal.ts)
- [packages/platform-apple/src/runner/runner-lease.ts](packages/platform-apple/src/runner/runner-lease.ts)
- [packages/platform-apple/src/runner/runner-lifecycle.ts](packages/platform-apple/src/runner/runner-lifecycle.ts)
- [packages/platform-apple/src/runner/runner-process-launch.ts](packages/platform-apple/src/runner/runner-process-launch.ts)
- [packages/platform-apple/src/runner/runner-session-types.ts](packages/platform-apple/src/runner/runner-session-types.ts)
- [packages/platform-apple/src/runner/runner-session.ts](packages/platform-apple/src/runner/runner-session.ts)
- [packages/platform-apple/src/runner/runner-source.ts](packages/platform-apple/src/runner/runner-source.ts)
- [packages/platform-apple/src/runner/runner-start-budget.ts](packages/platform-apple/src/runner/runner-start-budget.ts)
- [packages/platform-apple/src/runner/runner-toolchain-probe.ts](packages/platform-apple/src/runner/runner-toolchain-probe.ts)
- [packages/platform-apple/src/runner/runner-xctestrun.ts](packages/platform-apple/src/runner/runner-xctestrun.ts)
- [packages/platform-apple/src/system-surface-presence.test.ts](packages/platform-apple/src/system-surface-presence.test.ts)
- [packages/platform-apple/src/system-surface-presence.ts](packages/platform-apple/src/system-surface-presence.ts)

</details>



The **AgentDeviceRunner** is a native iOS/macOS XCTest bundle that serves as the primary automation engine for Apple platforms. It bypasses the limitations of standard `simctl` or `devicectl` by maintaining a persistent HTTP-based command session within an XCUITest process. This allows for sub-second interaction latency, advanced gesture synthesis, and high-fidelity accessibility snapshots.

## Runner Architecture and Lifecycle

The runner operates as a client-server system where the TypeScript daemon acts as the client and the `xcodebuild` process (running the `AgentDeviceRunnerUITests` target) acts as the server.

### TypeScript Runner Client
The runner client coordinates command execution, session lifecycle management, and host-capability integration [packages/platform-apple/src/runner/host.ts:22-35]().

### Runner Session Management
Sessions are managed via `ensureRunnerSession`, which utilizes a keyed lock per device to prevent race conditions during startup [packages/platform-apple/src/runner/runner-session.ts:98-105]().

**Runner Startup Sequence:**
1.  **Lease Acquisition**: Ensures no other `agent-device` instance is using the device [packages/platform-apple/src/runner/runner-session.ts:142-145]().
2.  **Artifact Preparation**: Validates or builds the `.xctestrun` file via `ensureXctestrunArtifact` [packages/platform-apple/src/runner/runner-session.ts:20-25]().
3.  **Process Launch**: Executes `xcodebuild` test runner processes through `launchRunnerProcess` [packages/platform-apple/src/runner/runner-session.ts:78]().

### Runner Session Flow
The following diagram illustrates the relationship between the TypeScript `RunnerSession` and native process spawning.

**Natural Language to Code Entity Mapping: Session Lifecycle**
```mermaid
sequenceDiagram
    participant D as "ensureRunnerSession()"
    participant S as "runner-session.ts"
    participant A as "runner-artifact.ts"
    participant X as "xcodebuild"

    D->>S: "ensureRunnerSession(device, options)"
    S->>A: "ensureXctestrunArtifact()"
    A->>X: "runCmdStreaming(xcodebuild)"
    X-->>S: "Runner Process Ready"
```
Sources: [packages/platform-apple/src/runner/runner-session.ts:102-145](), [packages/platform-apple/src/runner/runner-artifact.ts:31-54]()

---

## Artifact Management and xctestrun

The runner relies on a pre-compiled `.xctestrun` artifact to avoid the overhead of building the project during every session [packages/platform-apple/src/runner/runner-artifact.ts:31-54]().

-   **Caching**: Managed through cache metadata and derived path resolution utilities [packages/platform-apple/src/runner/runner-artifact.ts:39-43]().
-   **Environment Injection**: `prepareXctestrunWithEnv` clones base artifacts and injects runtime environment variables [packages/platform-apple/src/runner/runner-artifact.ts:67]().

Sources: [packages/platform-apple/src/runner/runner-artifact.ts:31-67]()

---

## RunnerLease and Process Isolation

To prevent multiple `xcodebuild` instances from colliding on the same physical or simulated device, the runner implements a `RunnerLease` system [packages/platform-apple/src/runner/runner-lease.ts:46-51]().

-   **Lease Locking**: `withRunnerLeaseLock` coordinates exclusive access per device ID [packages/platform-apple/src/runner/runner-session.ts:49-51]().
-   **Cleanup Adapters**: `runnerLeaseCleanupAdapter` handles stale lease releases and process termination [packages/platform-apple/src/runner/runner-disposal.ts:62]().

Sources: [packages/platform-apple/src/runner/runner-session.ts:46-51](), [packages/platform-apple/src/runner/runner-lease.ts:46-51](), [packages/platform-apple/src/runner/runner-disposal.ts:59-66]()

---

## Command Execution Pipeline and Text Entry

Commands are dispatched from TypeScript as JSON payloads over TCP/HTTP. Native text entry and typing pipelines manage focus, readiness, clearing, and character synthesis [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntry.swift:3-12]().

### Text Entry and Synthesis Pipeline
Text entry uses either standard XCUICoordinate interactions or the private XCTest synthesis path [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:36-63]().
-   **Synthesizer Protocol**: `TextEntrySynthesizing` declares `enterText(app:text:replacingExistingText:)` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:28-34]().
-   **Private Synthesizer**: `PrivateXCTestTextEntrySynthesizer` wraps `RunnerSynthesizedTextEntry` for direct key injection [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:36-63]().

**Natural Language to Code Entity Mapping: Text Entry & Gesture Execution**
```mermaid
graph TD
    subgraph TS_Space ["TypeScript Host Space"]
        RC["runIosRunnerCommand()"]
    end

    subgraph Native_Space ["Native XCTest Space"]
        TTR["typeTextReliably()"]
        SYNTH["PrivateXCTestTextEntrySynthesizer"]
        RSTE["RunnerSynthesizedTextEntry"]
        GEST["performCoordinateBackGesture()"]
    end

    RC --> TTR
    TTR --> SYNTH
    SYNTH --> RSTE
    RC --> GEST
```
Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextTyping.swift:7-16](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:28-63](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:76-83]()

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextEntry.swift:3-50](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SynthesizedTextEntry.swift:28-63](), [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TextTyping.swift:7-16]()

---

## Gesture Synthesis and Interaction Handling

Gestures and interactions are handled via helper methods supporting coordinate targets, drag profiles, and element filtering [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:15-83]().

-   **Drag Profiles**: `scrollDragProfile` determines whether to use `.controlledScroll` or `.fastSwipe` [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:25-29]().
-   **Selector Matching**: `findElement` resolves element candidates against selectors with optional non-hittable fallbacks [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:150-202]().

Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+Interaction.swift:15-202]()

---

