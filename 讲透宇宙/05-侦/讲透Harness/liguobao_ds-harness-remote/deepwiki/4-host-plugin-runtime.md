<!-- source: DeepWiki mcp.deepwiki.com · repo liguobao/ds-harness-remote · page 4 Host Plugin Runtime · fetched 2026-11-13 -->

# Host Plugin Runtime

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/protocol.md](docs/protocol.md)
- [packages/plugin/src/index.ts](packages/plugin/src/index.ts)
- [packages/plugin/src/service.ts](packages/plugin/src/service.ts)
- [packages/plugin/tests/plugin-lifecycle.test.ts](packages/plugin/tests/plugin-lifecycle.test.ts)
- [packages/protocol/src/index.ts](packages/protocol/src/index.ts)
- [packages/protocol/tests/control-frame.test.ts](packages/protocol/tests/control-frame.test.ts)
- [packages/protocol/tests/protocol.test.ts](packages/protocol/tests/protocol.test.ts)
- [scripts/verify-dsh-plugin.mjs](scripts/verify-dsh-plugin.mjs)

</details>



## Purpose and Scope

The Host Plugin Runtime (`HostPluginRuntime`) serves as the core server-side execution environment for `ds-harness-remote`, embedding within the DeepSeek Harness Cordis container architecture. It manages peer connection lifecycles, cryptographic identity verification, RPC message routing, and delegates workspace interactions to domain-specific bridges including Harness, CodeX, and Agent Client Protocol (ACP) backends. 

This is a parent overview page. For granular details regarding lifecycle execution, connection routing, gateway integration, and remote tools, refer to the child sections linked throughout this document.

---

## Architecture Overview

```mermaid
graph TD
    sub5["Cordis Container"]
    sub5 -->|apply| nodeApp["apply(ctx, entry) packages/plugin/src/index.ts:103-154"]
    nodeApp -->|activate| nodeRuntime["HostPluginRuntime packages/plugin/src/service.ts:64-82"]
    
    nodeRuntime --> nodeConn["ConnectionController packages/plugin/src/service.ts:65"]
    nodeConn -->|per-peer| nodeRouter["RpcRouter packages/plugin/src/service.ts:140-152"]
    
    nodeRouter --> nodeHarness["HarnessRemoteBridge packages/plugin/src/service.ts:101-121"]
    nodeRouter --> nodeCodex["CodexRemoteDomain packages/plugin/src/service.ts:97"]
    nodeRouter --> nodeAcp["AcpRemoteGateway packages/plugin/src/service.ts:98"]
    nodeRouter --> nodeFiles["RemoteFileViewerBridge packages/plugin/src/service.ts:123-126"]
```
*Sources: `packages/plugin/src/index.ts:103-154`, `packages/plugin/src/service.ts:64-152`*

---

## 4.1 Plugin Lifecycle, CLI and Configuration

The plugin initializes via the Cordis plugin entrypoint `apply()` and activates when the underlying `typertGateway` and `connection` services become available (`packages/plugin/src/index.ts:103-154`). It enforces manifest integrity through build verification scripts (`scripts/verify-dsh-plugin.mjs:1-35`), validates `dsh-plugin.json` configurations, manages Hot Module Replacement (HMR) safe settings bindings, and exposes a CLI for administrative workflows.

For full details on manifest verification, configuration schemas, control runtimes, and startup sequences, see [Plugin Lifecycle, CLI and Configuration](#4.1).

*Sources: `packages/plugin/src/index.ts:103-154`, `scripts/verify-dsh-plugin.mjs:1-35`*

---

## 4.2 Connection Controller and RPC Routing

The `ConnectionController` (`packages/plugin/src/service.ts:65`) coordinates multiple authenticated client peer channels, maintaining isolated state per connection. Incoming RPC payloads and events are dispatched through the `RpcRouter` (`packages/plugin/src/service.ts:140-152`), which handles loopback control routes, streaming telemetry, and protocol version enforcement.

For details on multi-client isolation, per-peer channels, and loopback dispatch, see [Connection Controller and RPC Routing](#4.2).

*Sources: `packages/plugin/src/service.ts:65-152`*

---

## 4.3 Harness Bridges and Typert Gateway

To support DeepSeek Harness workspaces, the host runtime leverages `HarnessRemoteBridge` alongside `TypertGatewaySwitch` and `LocalTypertGateway` (`packages/plugin/src/service.ts:101-122`, `packages/plugin/src/index.ts:124-151`). This subsystem translates remote protocol requests into native gateway operations while ensuring session format compatibility across remote plugin boundaries.

For details on protocol translation, gateways, and session wrappers, see [Harness Bridges and Typert Gateway](#4.3).

*Sources: `packages/plugin/src/service.ts:101-122`, `packages/plugin/src/index.ts:124-151`*

---

## 4.4 Files, Terminals and Remote Tools

The host plugin runtime provides remote tool handlers such as workspace file upload/download bounds, terminal session policies, and remote file content providers (`packages/plugin/src/service.ts:123-154`). These tools operate under strict access controls enforced by terminal owners and path authority resolvers.

For details on agent remote tools, file transfer size limits, and workspace integration, see [Files, Terminals and Remote Tools](#4.4).

*Sources: `packages/plugin/src/service.ts:123-154`, `packages/plugin/src/remote-tools.js`*

---

