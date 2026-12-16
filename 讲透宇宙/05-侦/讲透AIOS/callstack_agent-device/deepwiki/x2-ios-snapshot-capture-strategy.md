<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · extra page iOS Snapshot Capture Strategy · fetched 2026-11-16 -->

# iOS Snapshot Capture Strategy

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+MainThreadWork.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+MainThreadWork.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+ScreenRecorder.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+ScreenRecorder.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotAcquisition.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotAcquisition.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotExecution.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotExecution.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SystemModal.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SystemModal.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TvRemote.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+TvRemote.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+MainThreadWorkTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+MainThreadWorkTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+RecordingTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+RecordingTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotAcquisitionTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotAcquisitionTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotCapturePlanOccupancyTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotCapturePlanOccupancyTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotPresentationConformanceTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotPresentationConformanceTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotPresentationTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotPresentationTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotVisibilityFoldTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+SnapshotVisibilityFoldTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TransportTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TransportTests.swift)
- [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TvRemoteTests.swift](apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/UnitTests/RunnerTests+TvRemoteTests.swift)
- [apple/runner/README.md](apple/runner/README.md)
- [apple/snapshot-bridge/README.md](apple/snapshot-bridge/README.md)
- [apple/snapshot-bridge/SnapshotBridgeRuntime.m](apple/snapshot-bridge/SnapshotBridgeRuntime.m)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotModels.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotModels.swift)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentation.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentation.swift)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentationProjection.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentationProjection.swift)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFold.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFold.swift)
- [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFoldProjection.swift](apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFoldProjection.swift)
- [apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/ConformanceTests.swift](apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/ConformanceTests.swift)
- [apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/SnapshotPresentationProjectionTests.swift](apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/SnapshotPresentationProjectionTests.swift)
- [apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/SnapshotVisibilityFoldTests.swift](apple/snapshot-presentation/Tests/AgentDeviceSnapshotPresentationTests/SnapshotVisibilityFoldTests.swift)
- [contracts/fixtures/ios-snapshot-capture-hint.json](contracts/fixtures/ios-snapshot-capture-hint.json)
- [contracts/fixtures/snapshot-presentation-conformance.json](contracts/fixtures/snapshot-presentation-conformance.json)
- [packages/capture-kit/src/ios-snapshot-acquisition.ts](packages/capture-kit/src/ios-snapshot-acquisition.ts)
- [packages/capture-kit/src/ios-snapshot-engine/engine.test.ts](packages/capture-kit/src/ios-snapshot-engine/engine.test.ts)
- [packages/capture-kit/src/ios-snapshot-engine/engine.ts](packages/capture-kit/src/ios-snapshot-engine/engine.ts)
- [packages/capture-kit/src/ios-snapshot-engine/geometry.ts](packages/capture-kit/src/ios-snapshot-engine/geometry.ts)
- [packages/capture-kit/src/ios-snapshot-engine/index.ts](packages/capture-kit/src/ios-snapshot-engine/index.ts)
- [packages/capture-kit/src/ios-snapshot-engine/tree.ts](packages/capture-kit/src/ios-snapshot-engine/tree.ts)
- [packages/capture-kit/src/ios-snapshot-engine/types.ts](packages/capture-kit/src/ios-snapshot-engine/types.ts)
- [packages/capture-kit/src/ios-snapshot-planning.test.ts](packages/capture-kit/src/ios-snapshot-planning.test.ts)
- [packages/capture-kit/src/ios-snapshot-planning.ts](packages/capture-kit/src/ios-snapshot-planning.ts)
- [packages/capture-kit/src/snapshot/ios-snapshot-runtime.ts](packages/capture-kit/src/snapshot/ios-snapshot-runtime.ts)
- [packages/contracts/src/ios-snapshot.test.ts](packages/contracts/src/ios-snapshot.test.ts)
- [packages/contracts/src/ios-snapshot.ts](packages/contracts/src/ios-snapshot.ts)
- [packages/platform-android/src/__tests__/ui-hierarchy-inclusion.test.ts](packages/platform-android/src/__tests__/ui-hierarchy-inclusion.test.ts)
- [packages/platform-android/src/snapshot-capture.ts](packages/platform-android/src/snapshot-capture.ts)
- [packages/platform-apple/src/snapshot-observability.test.ts](packages/platform-apple/src/snapshot-observability.test.ts)
- [packages/platform-apple/src/snapshot-observability.ts](packages/platform-apple/src/snapshot-observability.ts)
- [packages/platform-apple/src/snapshot-route.test.ts](packages/platform-apple/src/snapshot-route.test.ts)
- [packages/platform-apple/src/snapshot-route.ts](packages/platform-apple/src/snapshot-route.ts)
- [packages/platform-apple/src/snapshot-source/adapter.test.ts](packages/platform-apple/src/snapshot-source/adapter.test.ts)
- [packages/platform-apple/src/snapshot-source/adapter.ts](packages/platform-apple/src/snapshot-source/adapter.ts)
- [packages/platform-apple/src/snapshot-source/fixtures/wire-vocabulary.json](packages/platform-apple/src/snapshot-source/fixtures/wire-vocabulary.json)
- [packages/platform-apple/src/snapshot-source/host.test.ts](packages/platform-apple/src/snapshot-source/host.test.ts)
- [packages/platform-apple/src/snapshot-source/lifecycle.test.ts](packages/platform-apple/src/snapshot-source/lifecycle.test.ts)
- [packages/platform-apple/src/snapshot-source/lifecycle.ts](packages/platform-apple/src/snapshot-source/lifecycle.ts)
- [packages/platform-apple/src/snapshot-source/protocol.test.ts](packages/platform-apple/src/snapshot-source/protocol.test.ts)
- [packages/platform-apple/src/snapshot-source/protocol.ts](packages/platform-apple/src/snapshot-source/protocol.ts)
- [packages/platform-apple/src/snapshot-source/tree.test.ts](packages/platform-apple/src/snapshot-source/tree.test.ts)
- [packages/platform-apple/src/snapshot-source/tree.ts](packages/platform-apple/src/snapshot-source/tree.ts)
- [packages/platform-apple/src/snapshot-source/types.ts](packages/platform-apple/src/snapshot-source/types.ts)
- [packages/platform-apple/src/snapshot-target.test.ts](packages/platform-apple/src/snapshot-target.test.ts)
- [packages/platform-apple/src/snapshot-target.ts](packages/platform-apple/src/snapshot-target.ts)
- [scripts/layering/contracts-implementation-policy.test.ts](scripts/layering/contracts-implementation-policy.test.ts)
- [scripts/layering/contracts-implementation-policy.ts](scripts/layering/contracts-implementation-policy.ts)
- [scripts/layering/rule-ids.ts](scripts/layering/rule-ids.ts)
- [scripts/layering/snapshot-assembly-presentation-policy.test.ts](scripts/layering/snapshot-assembly-presentation-policy.test.ts)

</details>



## Purpose and Scope

This page documents the iOS snapshot capture strategy for the `agent-device` platform. It covers the multi-tiered capture plan, the multi-backend execution chain (recursive tree traversal, private accessibility AX bridges, query sweeps, and simulator AX sources), the snapshot-source/tree bridge decoding logic, presentation projection and visibility folding, and the evaluation of quality verdicts and failure fallbacks across the Swift runner and TypeScript platform layers.

---

## Snapshot Capture Plan

The capture process is orchestrated by a structured capture plan executed within the XCTest runner (`AgentDeviceRunner`) and managed by route resolution on the TypeScript daemon side. The plan balances payload detail, traversal depth, and execution latency by bounding XCTest XPC calls within strict time slices.

When a snapshot is requested, the runner evaluates prerequisites such as system modal presence and application responsiveness. If the primary recursive tree capture encounters main-thread blocking or XPC timeouts (e.g., in complex feeds), the capture plan abandons the stalled XCTest tier without queueing subsequent queries, falling back to private accessibility or alternative acquisition channels [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotAcquisition.swift:75-107]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Incoming Snapshot Request"]
        B["System Surface / Modal Check"]
        C["Primary Bounded Tree Capture"]
        D["Private AX / Fallback Acquisition"]
        E["Quality and Projection Pipeline"]
    end

    subgraph "Code Entity Space"
        A --> SnapshotRoute["createAppleSnapshotRoute()"]
        SnapshotRoute --> B1["captureSnapshotRootBounded()"]
        B1 --> C1["runSnapshotCapturePlan()"]
        C1 --> D1["decodeSnapshotBridgeTree()"]
        D1 --> E1["SnapshotVisibilityFold.fold()"]
    end
```
Sources: [apple/runner/AgentDeviceRunner/AgentDeviceRunnerUITests/RunnerTests+SnapshotAcquisition.swift:35-107](), [packages/platform-apple/src/snapshot-route.ts](), [packages/platform-apple/src/snapshot-source/tree.ts:164-199]().

---

## Multi-Backend Chain

The capture subsystem routes requests through several backends depending on the target environment (Simulator vs. Physical Device) and runtime health:

1. **Recursive Tree (Public XCTest)**: The standard mechanism using `XCUIElement` snapshots. It performs a depth-first traversal, filtering nodes by visibility and interaction capability.
2. **Simulator AX Bridge (`simulator-ax-bridge`)**: On simulators, an out-of-process native bridge (`SnapshotBridge`) connects directly to the accessibility hierarchy via socket IPC, bypassing slow XCTest XPC roundtrips for eligible app targets [packages/platform-apple/src/snapshot-source/tree.test.ts:25-48]().
3. **Private AX Fallback**: When public XCTest serialization throws or times out (e.g., due to deep React Native DOMs or `kAXErrorIllegalArgument`), the runner utilizes private accessibility APIs with a depth ladder (e.g., limiting traversal depth recursively) to recover partial hierarchies.
4. **Query Sweep**: A flat element query fallback executed when tree serialization fails completely.

Sources: [packages/platform-apple/src/snapshot-source/tree.test.ts:25-85](), [packages/platform-apple/src/snapshot-route.test.ts:48-91]().

---

## Snapshot-Source / Tree Bridge

Raw accessibility hierarchies acquired from the out-of-process simulator bridge are decoded and normalized into structured nodes by `decodeSnapshotBridgeTree` [packages/platform-apple/src/snapshot-source/tree.ts:164-199]().

### Attribute Decoding & Viewport Evidence
The bridge parses standard Apple accessibility attributes (`XC_kAXXCAttributeElementType`, `XC_kAXXCAttributeFrame`, `XC_kAXXCAttributeTraits`, etc.) and derives runtime properties:
- **Hittability**: Derived geometrically from the node's enabled state, its bounding frame, and the reported viewport evidence (`SnapshotViewport`) [packages/platform-apple/src/snapshot-source/tree.test.ts:87-138]().
- **Remote Elements (`AXRemoteElement`)**: Identifies web views (`WKContentView`) and scene-hosting views (`_UISceneHostingView`) where UI content resides in a separate process boundary. If an opaque remote leaf reaches the viewport without cross-process traversal, it is tracked as an uncrossed boundary [packages/platform-apple/src/snapshot-source/tree.test.ts:174-205]().

```typescript
export type IosViewportEvidence =
  | Readonly<{ kind: 'reported'; rect: Rect }>
  | Readonly<{ kind: 'derived'; rect: Rect }>
  | Readonly<{ kind: 'missing'; reason: 'not-provided' | 'not-supported' | 'invalid' }>;
```
Sources: [packages/platform-apple/src/snapshot-source/tree.ts:1-199](), [packages/contracts/src/ios-snapshot.ts:110-116]().

---

## Presentation Projection and Visibility Fold

Once raw nodes are gathered, they pass through the visibility fold and presentation projection engines to eliminate occluded elements, truncate out-of-bounds hierarchies, and filter nodes based on user intent (e.g., `interactiveOnly` or specific semantic scoping).

### Visibility Folding
`SnapshotVisibilityFold` evaluates node bounding boxes against ancestor clipping rectangles (such as scroll containers like `ScrollView`, `CollectionView`, and `Table`) [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFold.swift:18-152](). 

### Presentation Projection
`SnapshotPresentation.project` transforms raw traversal nodes into presentation-ready nodes, applying projection policies (`regular` vs `raw`), depth restrictions, and subtree scoping [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentationProjection.swift:32-56]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Raw Accessibility Nodes"]
        B["Visibility Fold & Clipping"]
        C["Interactive Projection Filter"]
        D["Scope and Depth Limiting"]
        E["Presented Snapshot Nodes"]
    end

    subgraph "Code Entity Space"
        A --> Fold["SnapshotVisibilityFold.fold()"]
        Fold --> Decision["SnapshotVisibilityFold.traversalDecision()"]
        Decision --> Project["SnapshotPresentation.project()"]
        Project --> Presented["SnapshotPresentation.presentedNodes()"]
    end
```
Sources: [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotVisibilityFold.swift:100-164](), [apple/snapshot-presentation/Sources/AgentDeviceSnapshotPresentation/SnapshotPresentationProjection.swift:32-98]().

---

## Quality Verdicts and Fallbacks

The daemon and capture kit evaluate acquisition outcomes against expected schemas, recording any missing facts or degraded capabilities in `residue` arrays [packages/contracts/src/ios-snapshot.ts:127-167]().

### Acquisition Residue & Warnings
When certain facts cannot be proven by the primary source (e.g., hittability evidence missing due to an absent viewport, or interactive queries unsupported by raw source bridges), an `IosAcquisitionResidue` note is attached to the payload [packages/contracts/src/ios-snapshot.ts:127-167](). If an accessibility capture fails or encounters a system surface presentation (such as an alert modal over the app), the router falls back to the XCTest runner and attributes the capture lineaging to the host process rather than the app bundle [packages/platform-apple/src/snapshot-route.test.ts:96-121]().

Sources: [packages/contracts/src/ios-snapshot.ts:110-167](), [packages/platform-apple/src/snapshot-route.test.ts:96-146]().

---

