<!-- source: DeepWiki mcp.deepwiki.com · repo callstack/agent-device · page 5 Providers and Device Clouds · fetched 2026-11-16 -->

# Providers and Device Clouds

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [package.json](package.json)
- [packages/provider-testmu/README.md](packages/provider-testmu/README.md)
- [packages/provider-testmu/package.json](packages/provider-testmu/package.json)
- [packages/provider-testmu/src/connection.ts](packages/provider-testmu/src/connection.ts)
- [packages/provider-testmu/src/index.ts](packages/provider-testmu/src/index.ts)
- [packages/provider-testmu/src/plugin.ts](packages/provider-testmu/src/plugin.ts)
- [packages/provider-testmu/tsconfig.json](packages/provider-testmu/tsconfig.json)
- [packages/provider-testmu/tsdown.config.ts](packages/provider-testmu/tsdown.config.ts)
- [packages/proxy/package.json](packages/proxy/package.json)
- [scripts/__tests__/mcp-metadata.test.ts](scripts/__tests__/mcp-metadata.test.ts)
- [scripts/check-provider-plugin.mjs](scripts/check-provider-plugin.mjs)
- [scripts/sync-mcp-metadata.mjs](scripts/sync-mcp-metadata.mjs)
- [server.json](server.json)
- [smithery.yaml](smithery.yaml)
- [src/__tests__/cli-config.test.ts](src/__tests__/cli-config.test.ts)
- [src/__tests__/cloud-connect-auth.test.ts](src/__tests__/cloud-connect-auth.test.ts)
- [src/__tests__/cloud-connect-profile.test.ts](src/__tests__/cloud-connect-profile.test.ts)
- [src/__tests__/cloud-connect-testmu.test.ts](src/__tests__/cloud-connect-testmu.test.ts)
- [src/__tests__/remote-connection.test.ts](src/__tests__/remote-connection.test.ts)
- [src/cli/commands/connection-context.test.ts](src/cli/commands/connection-context.test.ts)
- [src/cli/commands/connection-context.ts](src/cli/commands/connection-context.ts)
- [src/cli/commands/connection-presentation.ts](src/cli/commands/connection-presentation.ts)
- [src/cli/commands/connection-runtime.ts](src/cli/commands/connection-runtime.ts)
- [src/cli/commands/connection.ts](src/cli/commands/connection.ts)
- [src/cli/commands/react-devtools.ts](src/cli/commands/react-devtools.ts)
- [src/sdk/limrun.ts](src/sdk/limrun.ts)
- [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts](test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts)
- [test/integration/remote-connection-process-isolation.test.ts](test/integration/remote-connection-process-isolation.test.ts)
- [website/docs/docs/aws-device-farm.md](website/docs/docs/aws-device-farm.md)
- [website/docs/docs/browserstack.md](website/docs/docs/browserstack.md)
- [website/docs/docs/device-clouds.md](website/docs/docs/device-clouds.md)
- [website/docs/docs/testmu.md](website/docs/docs/testmu.md)

</details>



This page provides a high-level overview of the provider plugin architecture and cloud/remote device provider integrations in `agent-device`. The platform abstracts physical hardware, local virtual runtimes, and remote cloud infrastructure behind a unified command and session interface.

For detailed documentation, refer to the child pages:
- [Provider Plugin Registry and Contracts](#5.1) — Plugin API (ADR 0034), manifests, credential fingerprinting, and the plugin validation script.
- [WebDriver Cloud Providers (TestMu, BrowserStack, AWS Device Farm)](#5.2) — The `@agent-device/provider-webdriver` integration, capability negotiation, and TestMu credential flows.
- [Limrun Provider](#5.3) — The `@agent-device/provider-limrun` package for session allocation, connection verification, and cloud runner wiring.

---

## Provider Architecture Overview

The agent daemon uses a provider-first integration model where execution targets are resolved via provider plugins or built-in runtimes. When a client executes `agent-device connect <provider>` or passes `--remote-config`, the CLI resolves profiles, fingerprints credentials, and establishes lease scopes before routing device commands [`src/cli/commands/connection-runtime.ts:63-147`].

```mermaid
graph TD
  sub0["CLI Command Input"] --> sub1["materializeRemoteConnectionForCommand"]
  sub1 --> sub2["primeProviderConnection"]
  sub2 --> sub3["resolveConnectProviderProfile"]
  sub3 --> sub4["Lease & Runtime Allocation"]
  sub4 --> sub5["AgentDeviceClient Execution"]

  classDef default stroke:#000,fill:none;
```
*Figure 1: Natural Language Space to Code Entity Space mapping for provider connection and materialization (`materializeRemoteConnectionForCommand`, `primeProviderConnection`, `resolveConnectProviderProfile`).*

Sources: `src/cli/commands/connection-runtime.ts:63-181`, `src/cli/commands/connection.ts:57-119`

---

## 5.1 Provider Plugin Registry and Contracts

The provider plugin architecture defines a strict separation between core daemon logic and external provider integrations. Plugins declare their capabilities, supported lease kinds, and required environment variables inside their package manifests using `agentDevicePlugin` metadata blocks [packages/provider-testmu/package.json:34-51].

Key aspects covered in the child page:
- **ADR 0034 & Plugin API**: Contracts governing how plugins register device runtimes, install routines, and artifact extractors.
- **Credential Fingerprinting**: Safe serialization of non-secret profiles without exposing private access tokens or API keys [website/docs/docs/device-clouds.md:38-41].
- **Builtin & External Inventory**: Discovery mechanisms for plugins like TestMu [`packages/provider-testmu/src/index.ts:1-27`] alongside core runtimes.
- **Validation Script**: The `scripts/check-provider-plugin.mjs` harness used in CI to verify plugin manifest conformance.

For details, see [Provider Plugin Registry and Contracts](#5.1).

Sources: `packages/provider-testmu/package.json:34-51`, `packages/provider-testmu/src/index.ts:1-27`, `website/docs/docs/device-clouds.md:27-41`

---

## 5.2 WebDriver Cloud Providers (TestMu, BrowserStack, AWS Device Farm)

Cloud providers that leverage WebDriver protocols are integrated via the `@agent-device/provider-webdriver` package. This layer translates agent commands into W3C WebDriver actions, handles cloud app uploads, and maps device feature profiles (such as orientation, locale, and network throttling) into vendor-specific capabilities like `bstack:options` [test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts:91-143].

```mermaid
graph TD
  node0["User Command open/install"] --> node1["bundledCloudWebDriverProvider"]
  node1 --> node2["createCloudWebDriverRuntime"]
  node2 --> node3["W3C WebDriver Session"]
  node3 --> node4["TestMu / BrowserStack / AWS Device Farm API"]

  classDef default stroke:#000,fill:none;
```
*Figure 2: Lease allocation and WebDriver runtime mapping across cloud providers (`bundledCloudWebDriverProvider`, `createCloudWebDriverRuntime`).*

Key aspects covered in the child page:
- **WebDriver Client & Interactor**: Abstracting element interaction, text typing with focus verification, and iOS snapshot capture over WebDriver sessions [website/docs/docs/device-clouds.md:52-55].
- **TestMu Integration**: Connection verification [`packages/provider-testmu/src/connection.ts:1-30`], environment variable bindings (`LT_USERNAME`, `LT_ACCESS_KEY`) [packages/provider-testmu/package.json:47-50], and plugin setup [`packages/provider-testmu/src/plugin.ts:1-30`].
- **Artifact Retrieval**: Post-close log, video, and report collection via `agent-device artifacts` [website/docs/docs/device-clouds.md:56-64].

For details, see [WebDriver Cloud Providers (TestMu, BrowserStack, AWS Device Farm)](#5.2).

Sources: `packages/provider-testmu/package.json:34-70`, `packages/provider-testmu/src/connection.ts:1-35`, `packages/provider-testmu/src/plugin.ts:1-35`, `test/integration/provider-scenarios/cloud-webdriver-provider-adapters.test.ts:35-150`, `website/docs/docs/device-clouds.md:1-64`

---

## 5.3 Limrun Provider

The `@agent-device/provider-limrun` package integrates on-demand virtualized iOS simulators and Android emulators through the Limrun cloud service. Unlike WebDriver-based cloud providers that allocate sessions during `open`, Limrun instances can be provisioned and verified during initial command preparation or explicitly via `agent-device connect limrun` [website/docs/docs/device-clouds.md:22-29].

Key aspects covered in the child page:
- **Session Allocation & Connection Verification**: Using `verifyLimrunConnection` to validate `LIMRUN_API_KEY` credentials and target availability [src/__tests__/cloud-connect-profile.test.ts:61-74].
- **Runtime Wiring**: Setting up platform runtimes for iOS and Android, app log streaming, and dependency configuration within client SDK integrations [`src/sdk/limrun.ts:1-40`].

For details, see [Limrun Provider](#5.3).

Sources: `src/sdk/limrun.ts:1-45`, `src/__tests__/cloud-connect-profile.test.ts:60-110`, `website/docs/docs/device-clouds.md:13-30`

---

