<!-- source: DeepWiki mcp.deepwiki.com · repo musistudio/claude-code-router · extra page Core Runtime Supervisor · fetched 2026-11-19 -->

# Core Runtime Supervisor

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [packages/core/src/gateway/application/gateway-service.ts](packages/core/src/gateway/application/gateway-service.ts)
- [packages/core/src/gateway/core-runtime/config-compiler.ts](packages/core/src/gateway/core-runtime/config-compiler.ts)
- [packages/core/src/gateway/core-runtime/supervisor.ts](packages/core/src/gateway/core-runtime/supervisor.ts)
- [packages/core/src/gateway/internal/shared.ts](packages/core/src/gateway/internal/shared.ts)
- [packages/core/src/gateway/request/pipeline.ts](packages/core/src/gateway/request/pipeline.ts)
- [packages/core/src/mcp/fusion-config.ts](packages/core/src/mcp/fusion-config.ts)
- [packages/core/src/proxy/undici-proxy-agent.ts](packages/core/src/proxy/undici-proxy-agent.ts)
- [packages/core/test/unit/agents/provider-plugin-runtime-identity.test.mjs](packages/core/test/unit/agents/provider-plugin-runtime-identity.test.mjs)
- [packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs](packages/core/test/unit/gateway/gateway-config-acceptance-timeout.test.mjs)
- [packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs](packages/core/test/unit/gateway/gateway-fetch-preload.test.mjs)

</details>



The Core Runtime Supervisor manages the lifecycle, execution environment, IPC communication channels, and configuration translation for isolated core gateway processes. It is responsible for spawning child runtime instances, establishing secure token-based authentication via IPC handshakes, enforcing strict startup timeouts, and compiling user-facing application configuration into low-level gateway formats.

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:1-182](), [packages/core/src/gateway/core-runtime/config-compiler.ts:1-51]()`

---

## 1. Node Runtime Selection and Process Spawning

When the gateway service boots under an isolated runtime mode, `spawnGatewayProcess()` resolves the appropriate Node.js executable path or Electron binary configured to run in Node execution mode (`ELECTRON_RUN_AS_NODE`). It provisions a child process using `node:child_process` with advanced IPC serialization enabled.

```mermaid
graph TD
    A["GatewayService"] -->|"calls"| B["spawnGatewayProcess()"]
    B -->|"resolves"| C["resolveGatewayNodeRuntime()"]
    B -->|"resolves"| D["resolveGatewayEntry()"]
    B -->|"builds env"| E["createGatewayProcessEnv()"]
    B -->|"spawns process"| F["child (ChildProcess)"]
    
    classDef default stroke:#000,fill:#fff;
```
*Figure 1: Core Runtime Process Spawning Pipeline*

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:52-70]()`

---

## 2. IPC Configuration Handshake and Auth Token

Once the child process is active, the supervisor transmits the compiled runtime configuration alongside a unique authentication token (`coreAuthToken`) via IPC message passing (`gateway:start`). The child acknowledges this payload by emitting a `gateway:config-accepted` message, resolving the `configAccepted` promise.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        S["spawnGatewayProcess()"]
        M["monitorGatewayConfigAcceptance()"]
        C["child.send({type: 'gateway:start'})"]
        R["gateway:config-accepted"]
    end

    S -->|"invokes"| C
    C -->|"sends IPC payload"| F["Child Gateway Process"]
    F -->|"returns message"| R
    R -->|"triggers"| M
    M -->|"resolves"| P["configAccepted Promise"]

    classDef default stroke:#000,fill:#fff;
```
*Figure 2: IPC Configuration Handshake Protocol*

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:77-101](), [packages/core/src/gateway/core-runtime/supervisor.ts:117-166]()`

---

## 3. Configuration Acceptance Timeouts

To guard against hanging module loads or blocked event loops during bootstrap, the supervisor enforces an acceptance timeout window. This budget defaults to 30 seconds (`defaultGatewayConfigAcceptanceTimeoutMs`) and can be customized via the `CCR_GATEWAY_CONFIG_TIMEOUT_MS` environment variable.

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:26-29](), [packages/core/src/gateway/core-runtime/supervisor.ts:104-115]()`

---

## 4. Health Checks and Process Lifecycle Monitoring

The supervisor tracks child exit codes, standard error streams, and stderr/stdout output limits (`gatewayChildOutputLimit`). Unhandled process terminations or failure signals during the startup phase trigger an error format utility (`formatCoreGatewayChildExit`) which aggregates stdout/stderr output for telemetry and logging.

Sources: `[packages/core/src/gateway/core-runtime/supervisor.ts:30-41](), [packages/core/src/gateway/core-runtime/supervisor.ts:144-177]()`

---

## 5. Config-Compiler Translation of AppConfig

The `compileCoreGatewayConfig()` function bridges user-facing application state (`AppConfig`) with the lower-level core gateway configuration schema. It normalizes provider credentials, filters disabled provider plugins, injects MCP tool artifacts, resolves virtual model profiles, and attaches sync headers for tracing and billing.

```mermaid
graph TD
    subcode ["Code Entity Space"]
        AC["AppConfig"]
        CC["compileCoreGatewayConfig()"]
        PC["normalizeProviderProtocol()"]
        BT["fusionBuiltinToolArtifacts()"]
        RC["Record<string, unknown> (Core Config)"]
    end

    AC -->|"passed into"| CC
    CC -->|"normalizes protocols"| PC
    CC -->|"generates artifacts"| BT
    PC -->|"produces"| RC
    BT -->|"produces"| RC

    classDef default stroke:#000,fill:#fff;
```
*Figure 3: Configuration Compiler Translation Flow*

Sources: `[packages/core/src/gateway/core-runtime/config-compiler.ts:43-112]()`

---

