<!-- source: DeepWiki mcp.deepwiki.com · repo code-yeongyu/oh-my-openagent · page 12 Computer Use and Desktop Automation · fetched 2026-11-19 -->

# Computer Use and Desktop Automation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/omo-native/bin/lib/computer-use-doctor.js](packages/omo-native/bin/lib/computer-use-doctor.js)
- [packages/omo-native/computer-use-doctor-runtime.ts](packages/omo-native/computer-use-doctor-runtime.ts)
- [packages/omo-native/computer-use-engine-probe.ts](packages/omo-native/computer-use-engine-probe.ts)
- [packages/omo-native/test/computer-use-doctor-failures.test.ts](packages/omo-native/test/computer-use-doctor-failures.test.ts)
- [packages/omo-native/test/computer-use-doctor.test.ts](packages/omo-native/test/computer-use-doctor.test.ts)
- [packages/omo-senpi/src/components/computer-use/engine-probe-phase.test.ts](packages/omo-senpi/src/components/computer-use/engine-probe-phase.test.ts)
- [packages/omo-senpi/src/components/computer-use/engine-probe.test.ts](packages/omo-senpi/src/components/computer-use/engine-probe.test.ts)
- [packages/omo-senpi/src/components/computer-use/engine-probe.ts](packages/omo-senpi/src/components/computer-use/engine-probe.ts)
- [packages/omo-senpi/src/components/computer-use/engine-source-parity.test.ts](packages/omo-senpi/src/components/computer-use/engine-source-parity.test.ts)
- [packages/omo-senpi/src/components/computer-use/engine-source.test.ts](packages/omo-senpi/src/components/computer-use/engine-source.test.ts)
- [packages/omo-senpi/src/components/computer-use/engine-source.ts](packages/omo-senpi/src/components/computer-use/engine-source.ts)
- [packages/omo-senpi/src/components/computer-use/index.passive-status.test.ts](packages/omo-senpi/src/components/computer-use/index.passive-status.test.ts)
- [packages/omo-senpi/src/components/computer-use/index.telemetry.test.ts](packages/omo-senpi/src/components/computer-use/index.telemetry.test.ts)
- [packages/omo-senpi/src/components/computer-use/index.test.ts](packages/omo-senpi/src/components/computer-use/index.test.ts)
- [packages/omo-senpi/src/components/computer-use/index.ts](packages/omo-senpi/src/components/computer-use/index.ts)
- [packages/omo-senpi/src/components/computer-use/index.unsupported-status.test.ts](packages/omo-senpi/src/components/computer-use/index.unsupported-status.test.ts)
- [packages/omo-senpi/src/components/computer-use/installed-engine.ts](packages/omo-senpi/src/components/computer-use/installed-engine.ts)
- [packages/omo-senpi/src/components/computer-use/installed-source-parity.test.ts](packages/omo-senpi/src/components/computer-use/installed-source-parity.test.ts)
- [packages/omo-senpi/src/components/computer-use/runtime.ts](packages/omo-senpi/src/components/computer-use/runtime.ts)
- [packages/senpi-desktop-engine/src/acquire.ts](packages/senpi-desktop-engine/src/acquire.ts)
- [packages/senpi-desktop-engine/src/index.ts](packages/senpi-desktop-engine/src/index.ts)
- [packages/senpi-desktop-engine/src/locator.ts](packages/senpi-desktop-engine/src/locator.ts)
- [packages/senpi-desktop-engine/test/acquire-errors.test.ts](packages/senpi-desktop-engine/test/acquire-errors.test.ts)
- [packages/senpi-desktop-engine/test/acquire.test.ts](packages/senpi-desktop-engine/test/acquire.test.ts)
- [packages/senpi-desktop-engine/test/locator.test.ts](packages/senpi-desktop-engine/test/locator.test.ts)
- [packages/senpi-desktop-tool/src/skill.ts](packages/senpi-desktop-tool/src/skill.ts)
- [packages/senpi-desktop-tool/src/tool-definition.ts](packages/senpi-desktop-tool/src/tool-definition.ts)

</details>



## Purpose and scope

Computer use connects the agent-facing tools and commands to a separate desktop runtime and engine. This parent page maps the main code entities and their relationships; detailed tool, engine, and safety behavior is covered by the child pages. The extension registers the surface at load time, while the implementation runtime is imported lazily when computer use is first activated or called. [packages/omo-senpi/src/components/computer-use/index.ts:81-89]()

Sources: `packages/omo-senpi/src/components/computer-use/index.ts`

## System overview

The `computer-use` component registers the `computer` tool, the `computer_actions` tool, and the `/computer` command through the desktop-tool registration package. When enabled and supported on the host, it creates a runtime that joins `ComputerHandle`, `TrackedDesktopService`, and the tool implementations. The service starts the engine child on activation rather than merely when the runtime is constructed. [packages/omo-senpi/src/components/computer-use/index.ts:1-17]()[packages/omo-senpi/src/components/computer-use/index.ts:81-89]()[packages/omo-senpi/src/components/computer-use/runtime.ts:27-52]()

The engine is a separate process. The host probes it over `--stdio`, validates its `engine.hello` and `capabilities` responses, and checks that the reported ABI and protocol version match the client’s expectations. The reported capabilities include the selected backend, capture and input support, permission states, display count, and stop-path status. [packages/omo-senpi/src/components/computer-use/engine-probe.ts:38-67]()[packages/omo-senpi/src/components/computer-use/engine-probe.ts:69-88]()[packages/omo-senpi/src/components/computer-use/engine-probe.ts:93-100]()

Sources: `packages/omo-senpi/src/components/computer-use/index.ts`, `packages/omo-senpi/src/components/computer-use/runtime.ts`, `packages/omo-senpi/src/components/computer-use/engine-probe.ts`

### Natural language concepts mapped to code

| Concept | Code entity |
|---|---|
| Computer-use extension | `createComputerUseComponent` |
| Agent-facing computer tools | `computerTool`, `computerActionsTool` |
| Session-level desktop handle | `ComputerHandle` |
| Desktop service and engine child | `TrackedDesktopService`, `createChild` |
| Engine handshake and capability check | `probeComputerUseEngine`, `engine.hello`, `capabilities` |
| Runtime diagnostics | `computerUseDoctorReport`, `formatComputerUseDoctorLines` |

[packages/omo-senpi/src/components/computer-use/index.ts:81-90]()[packages/omo-senpi/src/components/computer-use/runtime.ts:27-52]()[packages/omo-senpi/src/components/computer-use/engine-probe.ts:93-100]()[packages/omo-native/computer-use-doctor-runtime.ts:87-107]()[packages/omo-native/bin/lib/computer-use-doctor.js:40-74]()

Sources: `packages/omo-senpi/src/components/computer-use/index.ts`, `packages/omo-senpi/src/components/computer-use/runtime.ts`, `packages/omo-senpi/src/components/computer-use/engine-probe.ts`, `packages/omo-native/computer-use-doctor-runtime.ts`, `packages/omo-native/bin/lib/computer-use-doctor.js`

### Component-to-engine flow

```mermaid
flowchart LR
    user["Agent or user"]
    component["createComputerUseComponent"]
    tools["computerTool and computerActionsTool"]
    runtime["createComputerUseRuntime"]
    handle["ComputerHandle"]
    service["TrackedDesktopService"]
    child["engineChild"]
    engine["senpi-desktop-engine"]
    probe["engine.hello and capabilities"]
    user --> component
    component --> tools
    tools --> runtime
    runtime --> handle
    runtime --> service
    service --> child
    child --> engine
    engine --> probe
```

[packages/omo-senpi/src/components/computer-use/index.ts:81-89]()[packages/omo-senpi/src/components/computer-use/runtime.ts:27-52]()[packages/omo-senpi/src/components/computer-use/engine-probe.ts:93-100]()

Sources: `packages/omo-senpi/src/components/computer-use/index.ts`, `packages/omo-senpi/src/components/computer-use/runtime.ts`, `packages/omo-senpi/src/components/computer-use/engine-probe.ts`

## Tool surface and activation

The component exposes `/computer` for controls including `on`, `off`, `status`, `stop`, and `resume`. Registration can make the tools discoverable before the desktop implementation is loaded; the runtime is loaded on first use. Settings and host support determine whether a runtime is available, and the component wires permission events and control events into the extension. [packages/omo-senpi/src/components/computer-use/index.ts:81-89]()[packages/omo-senpi/src/components/computer-use/index.ts:99-139]()[packages/omo-senpi/src/components/computer-use/index.ts:141-153]()

For action schemas, the CUA adapter, activation policy, settings, permission events, and diagnostics, see [Computer Use Tool Surface](#12.1).

Sources: `packages/omo-senpi/src/components/computer-use/index.ts`

## Engine, protocol, and backends

The engine is located or acquired separately from the extension runtime. `defaultEngineChild` prioritizes an explicit `computer.engine_path`; in an OmO launch it can acquire the engine for that release, otherwise it uses the engine locator. Acquisition checks local candidates and cached releases, and verifies downloaded release content against its checksum before caching it. [packages/omo-senpi/src/components/computer-use/engine-source.ts:49-64]()[packages/senpi-desktop-engine/src/acquire.ts:72-85]()[packages/senpi-desktop-engine/src/acquire.ts:122-143]()

The client-engine boundary uses a line-oriented JSON-RPC probe over standard input and output. The handshake returns engine version, build SHA, ABI, and protocol version; a mismatch or malformed response is reported as a probe failure. Capabilities provide the host-facing summary of backend and desktop features. [packages/omo-senpi/src/components/computer-use/engine-probe.ts:38-67]()[packages/omo-senpi/src/components/computer-use/engine-probe.ts:69-88]()[packages/omo-senpi/src/components/computer-use/engine-probe.ts:90-100]()

For the Rust protocol types, engine binary, platform backends, and release packaging, see [Desktop Engine and Platform Backends](#12.2).

Sources: `packages/omo-senpi/src/components/computer-use/engine-source.ts`, `packages/senpi-desktop-engine/src/acquire.ts`, `packages/omo-senpi/src/components/computer-use/engine-probe.ts`

### Engine discovery and protocol path

```mermaid
flowchart TD
    settings["computer.engine_path"]
    source["defaultEngineChild"]
    locator["locateDesktopEngine"]
    acquire["acquireDesktopEngine"]
    cache["findCachedDesktopEngine"]
    child["engineChildFactory"]
    probe["probeComputerUseEngine"]
    hello["engine.hello"]
    caps["capabilities"]
    validate["validateProbe"]
    settings --> source
    source --> locator
    source --> acquire
    acquire --> cache
    locator --> child
    acquire --> child
    child --> probe
    probe --> hello
    probe --> caps
    hello --> validate
    caps --> validate
```

[packages/omo-senpi/src/components/computer-use/engine-source.ts:49-64]()[packages/senpi-desktop-engine/src/acquire.ts:38-70]()[packages/senpi-desktop-engine/src/acquire.ts:72-85]()[packages/omo-senpi/src/components/computer-use/engine-probe.ts:69-88]()[packages/omo-senpi/src/components/computer-use/engine-probe.ts:90-100]()

Sources: `packages/omo-senpi/src/components/computer-use/engine-source.ts`, `packages/senpi-desktop-engine/src/acquire.ts`, `packages/omo-senpi/src/components/computer-use/engine-probe.ts`

## Permissions, safety, and diagnostics

Computer use depends on host capabilities and permission states, which the engine reports as part of `capabilities`. The runtime passes permission-required handling into `TrackedDesktopService` and supplies a control-confirmation function to the tools; full access is treated as consent for desktop input. [packages/omo-senpi/src/components/computer-use/runtime.ts:16-24]()[packages/omo-senpi/src/components/computer-use/runtime.ts:33-44]()[packages/omo-senpi/src/components/computer-use/engine-probe.ts:44-62]()

The `computer-use` doctor report distinguishes disabled or unsupported configurations from missing engines, unavailable engines, and failed handshakes. For a ready engine, its output summarizes backend, capture/input/accessibility permissions, display state, and stop-path status. For macOS TCC handling, responsible-process detection, guardrails, and UI-action auditing, see [Permissions and Safety](#12.3). [packages/omo-native/computer-use-doctor-runtime.ts:25-65]()[packages/omo-native/computer-use-doctor-runtime.ts:87-143]()[packages/omo-native/bin/lib/computer-use-doctor.js:15-37]()

Sources: `packages/omo-senpi/src/components/computer-use/runtime.ts`, `packages/omo-senpi/src/components/computer-use/engine-probe.ts`, `packages/omo-native/computer-use-doctor-runtime.ts`, `packages/omo-native/bin/lib/computer-use-doctor.js`

### User-facing permission and health concepts mapped to code

```mermaid
flowchart LR
    concept["Permission and health status"]
    report["computerUseDoctorReport"]
    settings["resolveOmoComputerSettings"]
    probe["probeComputerUseEngine"]
    capabilities["DesktopCapabilities"]
    formatter["formatComputerUseDoctorLines"]
    output["computer use doctor output"]
    concept --> report
    report --> settings
    report --> probe
    probe --> capabilities
    report --> formatter
    capabilities --> formatter
    formatter --> output
```

[packages/omo-native/computer-use-doctor-runtime.ts:87-107]()[packages/omo-native/computer-use-doctor-runtime.ts:128-143]()[packages/omo-native/bin/lib/computer-use-doctor.js:15-37]()[packages/omo-native/bin/lib/computer-use-doctor.js:40-74]()

Sources: `packages/omo-native/computer-use-doctor-runtime.ts`, `packages/omo-native/bin/lib/computer-use-doctor.js`

## Child pages

- [Computer Use Tool Surface](#12.1) — Tool registration, schemas, activation, settings, host policy, events, and diagnostics.
- [Desktop Engine and Platform Backends](#12.2) — Engine protocol and binary, platform backends, build, and release packaging.
- [Permissions and Safety](#12.3) — Permission flows, safety guardrails, responsible-process handling, and audit logging.

Sources: `packages/omo-senpi/src/components/computer-use/index.ts`, `packages/omo-senpi/src/components/computer-use/runtime.ts`, `packages/omo-native/computer-use-doctor-runtime.ts`

---

