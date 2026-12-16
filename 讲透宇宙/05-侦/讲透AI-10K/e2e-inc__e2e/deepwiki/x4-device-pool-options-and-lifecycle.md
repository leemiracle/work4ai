<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · extra page Device Pool, Options and Lifecycle · fetched 2026-11-19 -->

# Device Pool, Options and Lifecycle

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/boot-newest-shut-down.md](.changeset/boot-newest-shut-down.md)
- [.changeset/dismiss-keyboard-jsdoc.md](.changeset/dismiss-keyboard-jsdoc.md)
- [.changeset/mobile-prepare-step-times.md](.changeset/mobile-prepare-step-times.md)
- [docs/mobile.mdx](docs/mobile.mdx)
- [docs/reference/mobile.mdx](docs/reference/mobile.mdx)
- [packages/mobile/README.md](packages/mobile/README.md)
- [packages/mobile/src/device.ts](packages/mobile/src/device.ts)
- [packages/mobile/src/errors.ts](packages/mobile/src/errors.ts)
- [packages/mobile/src/options.ts](packages/mobile/src/options.ts)
- [packages/mobile/src/pool.ts](packages/mobile/src/pool.ts)
- [packages/mobile/src/surface.ts](packages/mobile/src/surface.ts)
- [packages/mobile/tests/unit/engine.test.ts](packages/mobile/tests/unit/engine.test.ts)
- [packages/mobile/tests/unit/errors.test.ts](packages/mobile/tests/unit/errors.test.ts)
- [packages/mobile/tests/unit/provider.test.ts](packages/mobile/tests/unit/provider.test.ts)
- [plugins/e2e/skills/e2e/references/setup.md](plugins/e2e/skills/e2e/references/setup.md)
- [skills/e2e/references/setup.md](skills/e2e/references/setup.md)

</details>



The mobile engine (`@e2e-dev/mobile`) bridges the e2e runner to iOS simulators, Android emulators, and physical devices via the `agent-device` client [docs/reference/mobile.mdx:8-10](). This page details the configuration surface provided by `mobile()`, the allocation mechanics of the `DevicePool`, slot bindings across workers, the initialization and execution lifecycle of surfaces, and the error translation pipeline.

---

## 1. `mobile()` Options and Configuration

The `mobile(options)` factory function accepts a `MobileOptions` configuration object [packages/mobile/src/options.ts:53-123](). These options specify platform constraints, device targets, session namespaces, snapshot detail levels, and settling budgets [packages/mobile/src/options.ts:54-123]().

```ts
export interface MobileOptions {
  readonly platform: MobilePlatform;
  readonly device?: string | readonly string[] | DeviceProvider | undefined;
  readonly session?: string | undefined;
  readonly snapshot?: 'full' | 'interactive' | undefined;
  readonly settle?: number | false | undefined;
  readonly transition?: number | undefined;
  readonly videoTouches?: boolean | undefined;
}
```
*Sources: [packages/mobile/src/options.ts:53-123](), [docs/reference/mobile.mdx:77-90]()*

The configuration validator checks option keys at load time. Supplying unknown keys (e.g. `mobile({ app })`) or malformed parameters throws an `INVALID_CONFIG` `EngineError` [packages/mobile/tests/unit/engine.test.ts:107-118]().

```mermaid
graph TD
  UserConfig["UserConfig e2e.config.ts"] -->|Passes| MobileFactory["mobile(options)"]
  MobileFactory -->|Validates| ValidateOpts["Validate MobileOptions schema"]
  ValidateOpts -->|Unknown Key| ThrowInvalidConfig["Throw INVALID_CONFIG EngineError"]
  ValidateOpts -->|Valid| ExportEngine["Export Mobile Engine instance"]

  subCode1["packages/mobile/src/engine.ts"]
  subCode2["packages/mobile/tests/unit/engine.test.ts"]
```
*Sources: [packages/mobile/tests/unit/engine.test.ts:107-118](), [docs/reference/mobile.mdx:95-101]()*

---

## 2. Device Pool and Slot Bindings

When running tests in parallel across multiple worker processes, the engine relies on a `DevicePool` to provision and bind devices to worker slots [packages/mobile/src/surface.ts:3-8]().

### Device Selection Strategy
- **Explicit String/List**: When `device` is a string or array of strings, each entry maps directly to a worker slot [packages/mobile/src/options.ts:58-60]().
- **Omitted Pool**: If `device` is omitted, the engine queries `agent-device` for all booted devices matching the requested `platform` during `prepare` [packages/mobile/src/options.ts:60-66](). If no devices are booted, `agent-device` automatically boots a shut-down device (prioritizing phones/tablets over TVs, newest OS versions, and name order) [packages/mobile/src/options.ts:62-66]().
- **Hosted Devices (`DeviceProvider`)**: A custom `DeviceProvider` leases remote/hosted devices [packages/mobile/src/options.ts:66-75](). The provider's `acquire()` method assigns a `DeviceLease` containing a daemon endpoint URL, auth token, and device identifier per slot [packages/mobile/tests/unit/provider.test.ts:28-40]().

```mermaid
graph TD
  Prepare["Engine prepare() phase"] --> CheckDevice{"device option type?"}
  CheckDevice -->|Omitted| QueryBooted["Query booted platform devices via agent-device"]
  CheckDevice -->|String List| MapSlots["Map worker slots to list indices"]
  CheckDevice -->|DeviceProvider| LeaseCloud["Call DeviceProvider.acquire() per slot"]
  QueryBooted --> BindSlots["Establish SlotBindings"]
  MapSlots --> BindSlots
  LeaseCloud --> BindSlots

  subCode1["packages/mobile/src/pool.ts"]
  subCode2["packages/mobile/src/provider.ts"]
```
*Sources: [packages/mobile/src/options.ts:57-77](), [packages/mobile/tests/unit/provider.test.ts:78-117]()*

---

## 3. Warm-up and Surface Lifecycle

The mobile engine implements the `e2e/engine` contract, managing lifecycle phases from global test suite preparation down to individual test attempt execution.

```mermaid
sequenceDiagram
  participant Runner as E2E Runner
  participant Engine as Mobile Engine
  participant Pool as DevicePool / Provider
  participant Surface as AgentDeviceSurface

  Runner->>Engine: prepare(prepareInfo)
  Engine->>Pool: Acquire leases / detect booted devices
  Pool--returns-->Engine: Slot bindings & daemon connections
  Engine--returns-->Runner: Worker environment variables

  Runner->>Engine: startAttempt(attemptContext)
  Engine->>Surface: Initialize client for worker slot session
  Surface->>Surface: boot device / connect daemon
  Surface->>Surface: session.restart() / open pinned app
  Surface--returns-->Runner: Attempt ready

  Runner->>Surface: observe() / perform() / locate()
  Surface--executes-->AgentDevice: Native command stream

  Runner->>Engine: finish(finishInfo)
  Engine->>Pool: Release device leases / close sessions
```
*Sources: [packages/mobile/src/surface.ts:3-13](), [packages/mobile/tests/unit/provider.test.ts:78-136]()*

### Lifecycle Methods
1. **`prepare()`**: Evaluates environment variables, interacts with `DeviceProvider` or local device discovery, and passes slot bindings to child workers via process environment variables [packages/mobile/tests/unit/provider.test.ts:78-118]().
2. **`startAttempt()`**: Instantiates the `AgentDeviceSurface` for the current worker attempt, boots or wakes the target device, and resets state or restarts the pinned application [packages/mobile/tests/unit/engine.test.ts:52-57]().
3. **`observe()` / `perform()`**: Captures semantic accessibility trees with coordinate maps, executes pointer/keyboard gestures, and handles transition delays (`transition` and `settle` budgets) [packages/mobile/src/options.ts:91-114](), [packages/mobile/src/surface.ts:3-13]().
4. **`finish()`**: Cleans up active sessions and releases provider leases back to the host infrastructure [packages/mobile/tests/unit/provider.test.ts:126-136]().

---

## 4. Error Taxonomy and Translation

Failures originating from `agent-device` or simulator runtimes are intercepted by `translateError` and `staleOr` in `packages/mobile/src/errors.ts` [packages/mobile/src/errors.ts:1-25](). They are mapped onto the standard `e2e/engine` error taxonomy so that agent recovery loops and test reporting correctly categorize faults.

| `agent-device` Failure Condition | Mapped Engine Error Code | Retryable? |
| :--- | :--- | :--- |
| `AbortError` / Cancelled signal | `CANCELLED` | No [packages/mobile/src/errors.ts:7] |
| `SESSION_NOT_FOUND` / missing session | `INVALID_STATE` | No [packages/mobile/src/errors.ts:8] |
| `UNSUPPORTED_OPERATION` / `NOT_IMPLEMENTED` | `UNSUPPORTED_CAPABILITY` | No [packages/mobile/src/errors.ts:9-10] |
| Stale reference (`ref_not_found`, `ref_frame_expired`) | `NODE_STALE` | Yes [packages/mobile/src/errors.ts:11] |
| Target still moving (`target_still_moving`, `dispatched: no`) | `NODE_STALE` | Conditional [packages/mobile/src/errors.ts:12] |
| iOS runner busy / wedged / timeout | `ENGINE_FAILURE` (preserves hint) | No [packages/mobile/src/errors.ts:13-15] |

*Sources: [packages/mobile/src/errors.ts:1-25](), [packages/mobile/tests/unit/errors.test.ts:12-87]()*

```mermaid
graph TD
  RawError["agent-device AppError or Error"] --> CheckClassified{Is already EngineError/TestError?}
  CheckClassified -->|Yes| PassThrough["Return Error untouched"]
  CheckClassified -->|No| CheckCode{Analyze code & details.reason}
  
  CheckCode -->|SESSION_NOT_FOUND| MapState["INVALID_STATE"]
  CheckCode -->|UNSUPPORTED_OPERATION| MapUnsupported["UNSUPPORTED_CAPABILITY"]
  CheckCode -->|ref_frame_expired / stale| MapStale["NODE_STALE (retryable: true)"]
  CheckCode -->|Boot/Runner Timeout| MapEngine["ENGINE_FAILURE (preserve hints)"]

  subCode1["packages/mobile/src/errors.ts"]
  subCode2["packages/mobile/tests/unit/errors.test.ts"]
```
*Sources: [packages/mobile/src/errors.ts:33-124](), [packages/mobile/tests/unit/errors.test.ts:12-124]()*

---

