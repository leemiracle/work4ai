<!-- source: DeepWiki mcp.deepwiki.com · repo e2e-inc/e2e · extra page Device Fixture, Nodes and Tools · fetched 2026-11-19 -->

# Device Fixture, Nodes and Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.changeset/bump-deps-2026-11-07.md](.changeset/bump-deps-2026-11-07.md)
- [.changeset/mobile-null-device-provider.md](.changeset/mobile-null-device-provider.md)
- [apps/mobile-benchmark/app.json](apps/mobile-benchmark/app.json)
- [apps/mobile-benchmark/src/Examples/ControlInventory.tsx](apps/mobile-benchmark/src/Examples/ControlInventory.tsx)
- [apps/mobile-benchmark/tests-capture/snapshots.e2e.ts](apps/mobile-benchmark/tests-capture/snapshots.e2e.ts)
- [apps/mobile-benchmark/tests/controls.e2e.ts](apps/mobile-benchmark/tests/controls.e2e.ts)
- [apps/mobile-benchmark/tests/device-fixture.e2e.ts](apps/mobile-benchmark/tests/device-fixture.e2e.ts)
- [apps/mobile-benchmark/tests/flows-lists.e2e.ts](apps/mobile-benchmark/tests/flows-lists.e2e.ts)
- [apps/testbed/tests/fill.e2e.ts](apps/testbed/tests/fill.e2e.ts)
- [packages/e2e/tests/integration/open-session.test.ts](packages/e2e/tests/integration/open-session.test.ts)
- [packages/mobile/src/bindings.ts](packages/mobile/src/bindings.ts)
- [packages/mobile/src/engine.ts](packages/mobile/src/engine.ts)
- [packages/mobile/src/index.ts](packages/mobile/src/index.ts)
- [packages/mobile/src/links.ts](packages/mobile/src/links.ts)
- [packages/mobile/src/nodes.ts](packages/mobile/src/nodes.ts)
- [packages/mobile/src/provider.ts](packages/mobile/src/provider.ts)
- [packages/mobile/src/support.ts](packages/mobile/src/support.ts)
- [packages/mobile/src/tools.ts](packages/mobile/src/tools.ts)
- [packages/mobile/tests/unit/captured-snapshots.test.ts](packages/mobile/tests/unit/captured-snapshots.test.ts)
- [packages/mobile/tests/unit/links.test.ts](packages/mobile/tests/unit/links.test.ts)
- [packages/mobile/tests/unit/nodes.test.ts](packages/mobile/tests/unit/nodes.test.ts)
- [packages/mobile/tests/unit/support.test.ts](packages/mobile/tests/unit/support.test.ts)
- [packages/mobile/tests/unit/tools.test.ts](packages/mobile/tests/unit/tools.test.ts)

</details>



## Purpose and Scope

This document details the internal architecture and implementation of the device fixture, accessibility node projection pipeline, agent-side mobile tools, and deep-link security policies provided by the `@e2e-dev/mobile` package (`packages/mobile/src/engine.ts`). It governs how mobile applications are interacted with via `agent-device`, how raw accessibility trees are converted into standard `SemanticNode` structures, how AI agent tools interact with target devices, and how deep links are validated to enforce security invariants.

Sources: `[packages/mobile/src/engine.ts:1-76]()`, `[packages/mobile/src/nodes.ts:1-40]()`

---

## 1. Device Fixture and Control APIs

The mobile engine injects a `device` fixture into tests via `test.extend<{ device: Device }>()` (`[packages/mobile/src/index.ts:22-26]()`). The `device` fixture exposes control over the hardware and OS environment, including appearance, orientation, clipboard, app lifecycle states, and deep linking.

```
Title: "Device Fixture Method Routing"
graph TD
    subgraph "Test Authoring Space"
        A["device.setAppearance"] --> B["AgentDeviceSurface"]
        C["device.setOrientation"] --> B
        D["device.openLink"] --> B
        E["device.home"] --> B
    end
    subgraph "Code Entity Space"
        B --> F["AgentDeviceSurface.command"]
        F --> G["agent-device Client"]
    end
```
Sources: `[packages/mobile/src/index.ts:22-30]`, `[packages/mobile/src/engine.ts:52-64]`, `[apps/mobile-benchmark/tests/device-fixture.e2e.ts:12-59]`

- **Appearance & Orientation**: `device.setAppearance('dark' | 'light')` and `device.setOrientation('portrait' | 'landscape-left' | ...)` modify device-level presentation traits (`[apps/mobile-benchmark/tests/device-fixture.e2e.ts:19-41]()`).
- **Clipboard**: `device.setClipboard(text)` and `device.clipboard()` manage the host/emulator clipboard state (`[apps/mobile-benchmark/tests/device-fixture.e2e.ts:47-51]`).
- **App Lifecycle**: `device.home()`, `device.openApp(bundleId)`, `device.closeApp()`, and `device.back()` manage process states and navigation stacks (`[apps/mobile-benchmark/tests/device-fixture.e2e.ts:53-105]()`).
- **Unstable Raw Access**: `device.unstable_raw` exposes direct handles to the underlying `agent-device` client, session name, and device identifiers for low-level assertions (`[apps/mobile-benchmark/tests/device-fixture.e2e.ts:109-116]()`).

Sources: `[apps/mobile-benchmark/tests/device-fixture.e2e.ts:12-117]()`

---

## 2. Node Projection and Accessibility Tree

The `agent-device` daemon returns a flat list of accessibility snapshot nodes containing tree coordinates (`index`, `parentIndex`, `depth`) and platform-specific element types. The projection module (`packages/mobile/src/nodes.ts`) rebuilds this into a hierarchical `SemanticNode` tree, mapping platform element types to the closed role vocabulary used by `screen.getByRole()` and trace relocation (`[packages/mobile/src/nodes.ts:1-12]()`).

```
Title: "Node Projection Pipeline"
graph TD
    subgraph "Raw Data Space"
        A["RawNode[] from agent-device"] --> B["projectSnapshot"]
    end
    subgraph "Code Entity Space"
        B --> C["ROLE_MAP translation"]
        C --> D["mayTakeText analysis"]
        D --> E["ProjectedSnapshot roots & index"]
    end
```
Sources: `[packages/mobile/src/nodes.ts:1-40]`, `[packages/mobile/src/nodes.ts:43-96]`

### Key Projection Structures and Functions

- **`RawNode`**: A partial accessibility snapshot node type (`[packages/mobile/src/nodes.ts:18-18]()`).
- **`ProjectedNode` & `ProjectedSnapshot`**: Represents fully structured nodes mapped with `id`, platform-agnostic `ref`, semantic `kind`, attributes, and parent links (`[packages/mobile/src/nodes.ts:20-40]()`).
- **`ROLE_MAP`**: Translates platform element types (e.g., `text-field`, `switch`, `cell`) onto standard web-compatible accessibility roles (`textbox`, `switch`, `listitem`) (`[packages/mobile/src/nodes.ts:47-96]()`).
- **`mayTakeText(node)`**: Evaluates whether a node can accept input text, validating input roles and React Native custom-drawn structures (`[packages/mobile/src/nodes.ts:110-117]()`).

Sources: `[packages/mobile/src/nodes.ts:10-117]`, `[packages/mobile/tests/unit/nodes.test.ts:15-66]`

---

## 3. Agent-Side Tools (`mobileTools`)

The `@e2e-dev/mobile/tools` entrypoint exports agent-driven tools (`mobileTools()`) that allow models to execute broader interactions beyond core grammar verbs (`[packages/mobile/src/tools.ts:1-16]()`).

```
Title: "Mobile Tools Dispatch Architecture"
graph TD
    subgraph "Natural Language Space"
        A["Model Tool Call: open_app / swipe / alert"] --> B["mobileTools"]
    end
    subgraph "Code Entity Space"
        B --> C["requireSurface"]
        C --> D["AgentDeviceSurface"]
        D --> E["agent-device interactions & command APIs"]
    end
```
Sources: `[packages/mobile/src/tools.ts:1-80]`, `[packages/mobile/src/tools.ts:88-139]`

### Exported Tool Definitions

- **`open_app`**: Brings an application to the foreground. Supports returning to the app under test or targeting a specific bundle id, package, or display name with optional relaunch semantics (`[packages/mobile/src/tools.ts:88-110]()`).
- **`swipe`**: Executes free-form coordinate-based swiping in logical pixels to trigger row actions or dismiss sheets (`[packages/mobile/src/tools.ts:111-125]()`).
- **`alert`**: Automatically accepts or dismisses system alerts and permission permission prompts (`[packages/mobile/src/tools.ts:126-140]()`).

Each tool is decorated with `ToolAnnotations` specifying mutation states and supported platforms (`[packages/mobile/src/tools.ts:81-84]()`).

Sources: `[packages/mobile/src/tools.ts:62-140]()`

---

## 4. Deep Links and Navigation Security

The `device.openLink()` mechanism relies on URI validation rules defined in `packages/mobile/src/links.ts` (`[packages/mobile/src/links.ts:1-12]()`). It enforces protocol safety constraints to prevent arbitrary local file disclosures and browser-wrapper exploits.

- **`FORBIDDEN_PROTOCOLS`**: Explicitly blocks protocols such as `file:`, `data:`, `javascript:`, `view-source:`, `blob:`, and `filesystem:` (`[packages/mobile/src/links.ts:16-16]()`).
- **`isLink(value)`**: Determines whether a string represents an absolute custom scheme URL rather than a package/bundle name (`[packages/mobile/src/links.ts:27-29]()`).
- **`linkTarget(input)`**: Parses absolute URLs while sanitizing error outputs to prevent echoing sensitive security tokens (e.g., magic links) present in query parameters or user info (`[packages/mobile/src/links.ts:45-57]()`).
- **`assertAppId(app)`**: Validates strings passed to `openApp`, rejecting malformed or forbidden scheme inputs (`[packages/mobile/src/links.ts:67-75]()`).

Sources: `[packages/mobile/src/links.ts:1-84]`, `[packages/mobile/tests/unit/links.test.ts:4-60]`

---

