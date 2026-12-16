<!-- source: DeepWiki mcp.deepwiki.com · repo kortix-ai/CompanyOS · page 4 Sandbox Agent Daemon (kortixd) · fetched 2026-11-19 -->

# Sandbox Agent Daemon (kortixd)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/learnings/entries/2026-11-12T123851Z-cap-an-in-place-recovery-the-provider-accepts-but-never-boot.md](.agents/skills/learnings/entries/2026-11-12T123851Z-cap-an-in-place-recovery-the-provider-accepts-but-never-boot.md)
- [apps/api/src/__tests__/integration-in-place-recovery-cap.test.ts](apps/api/src/__tests__/integration-in-place-recovery-cap.test.ts)
- [apps/api/src/projects/lib/compile-agent-config.test.ts](apps/api/src/projects/lib/compile-agent-config.test.ts)
- [apps/api/src/projects/lib/compile-agent-config.ts](apps/api/src/projects/lib/compile-agent-config.ts)
- [apps/api/src/projects/lib/session-runtime-env.test.ts](apps/api/src/projects/lib/session-runtime-env.test.ts)
- [apps/api/src/projects/lib/session-runtime-env.ts](apps/api/src/projects/lib/session-runtime-env.ts)
- [apps/api/src/projects/lib/sessions.ts](apps/api/src/projects/lib/sessions.ts)
- [apps/api/src/projects/reaping/parked-runtime-verification-writes.test.ts](apps/api/src/projects/reaping/parked-runtime-verification-writes.test.ts)
- [apps/api/src/projects/reaping/parked-runtime-verification.test.ts](apps/api/src/projects/reaping/parked-runtime-verification.test.ts)
- [apps/api/src/projects/reaping/parked-runtime-verification.ts](apps/api/src/projects/reaping/parked-runtime-verification.ts)
- [apps/api/src/projects/reaping/stuck-provisioning.ts](apps/api/src/projects/reaping/stuck-provisioning.ts)
- [apps/api/src/projects/runtime-identity-park-ledger.test.ts](apps/api/src/projects/runtime-identity-park-ledger.test.ts)
- [apps/api/src/projects/runtime-identity.ts](apps/api/src/projects/runtime-identity.ts)
- [apps/api/src/projects/session-lifecycle/actions.ts](apps/api/src/projects/session-lifecycle/actions.ts)
- [apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts](apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts)
- [apps/kortix-sandbox-agent-server/src/main.ts](apps/kortix-sandbox-agent-server/src/main.ts)

</details>



The Sandbox Agent Daemon (`kortixd`, located in `apps/kortix-sandbox-agent-server`) is the in-sandbox execution harness responsible for running agent loops, managing local file and git operations, enforcing security boundaries, and streaming turns back to the CompanyOS platform. It serves as the primary runtime coordinator inside each isolated sandbox environment.

For detailed information on specific subsystems, refer to the child pages:
- [pi Harness & Turn Streaming](#4.1)
- [Platform Tools & Managed Skills](#4.2)

---

## 1. Daemon Lifecycle, Entrypoint & Subcommands

The daemon entrypoint (`apps/kortix-sandbox-agent-server/src/main.ts`) initializes logging, loads configuration, resolves runtime harness assets, and starts the static preview web server and proxy router [apps/kortix-sandbox-agent-server/src/main.ts:11-43](). Before booting the full proxy and agent loop, the binary inspects command-line subcommands to handle specialized container operations such as acting as a git credential helper, warming package caches during image builds, or baking runtime state [apps/kortix-sandbox-agent-server/src/main.ts:45-109]().

### Title: Daemon Boot and Subcommand Routing
```mermaid
graph TD
    EntryPoint["main.ts [apps/kortix-sandbox-agent-server/src/main.ts:11]"] --> CheckCmd{Subcommand?}
    CheckCmd -- "git-credential" --> GitCred["runGitCredentialHelper [apps/kortix-sandbox-agent-server/src/main.ts:51]"]
    CheckCmd -- "warm-pi-packages" --> WarmPkg["warmPiSystemPackages [apps/kortix-sandbox-agent-server/src/main.ts:55]"]
    CheckCmd -- "bake-runtime-assets-state" --> BakeAssets["bakeRuntimeAssetsState [apps/kortix-sandbox-agent-server/src/main.ts:67]"]
    CheckCmd -- "management CLI" --> CliDispatch["dispatchCli [apps/kortix-sandbox-agent-server/src/main.ts:85]"]
    CheckCmd -- "default / serve" --> MainBoot["main [apps/kortix-sandbox-agent-server/src/main.ts:11]"]
    MainBoot --> StaticWeb["startStaticWebServer [apps/kortix-sandbox-agent-server/src/main.ts:34]"]
    MainBoot --> StartProxy["startProxy [apps/kortix-sandbox-agent-server/src/main.ts:37]"]
```
Sources: `apps/kortix-sandbox-agent-server/src/main.ts:11-110`

---

## 2. Proxy Authentication & Security Gates

The daemon proxy protects internal sandbox resources by enforcing strict request authentication [apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts:4-10](). The `/kortix/health` endpoint remains publicly accessible without credentials to allow health checks and container readiness probes [apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts:74-84](). All other routes require a valid `X-Kortix-User-Context` header signed with the sandbox token; missing or invalid tokens result in `401 Unauthorized` or `503 Service Unavailable` if unconfigured [apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts:4-10]().

Sources: `apps/kortix-sandbox-agent-server/src/__tests__/proxy-auth.test.ts:1-161`

---

## 3. Runtime Environment & Agent Config Compilation

Before the sandbox daemon initiates its runtime loops, the API service compiles project configurations (`kortix.yaml`) into compiled agent sets (`KORTIX_COMPILED_AGENT_CONFIG`) and injects necessary environment variables such as `KORTIX_HARNESS=pi`, `KORTIX_PROJECT_ID`, and `KORTIX_SESSION_ID` [apps/api/src/projects/lib/session-runtime-env.ts:83-133](). The compiler parses agent prompts, permissions, and tools while converting invalid manifest sections into non-fatal issues [apps/api/src/projects/lib/compile-agent-config.ts:127-133]().

### Title: Runtime Configuration and Environment Compilation Pipeline
```mermaid
graph TD
    Manifest["kortix.yaml manifest"] --> Compile["compileAgentConfig [apps/api/src/projects/lib/compile-agent-config.ts:127]"]
    Compile --> AgentSet["CompiledAgentSet"]
    AgentSet --> EnvBuilder["buildSessionRuntimeEnv [apps/api/src/projects/lib/session-runtime-env.ts:83]"]
    EnvBuilder --> SandboxEnv["Sandbox Environment Vars (KORTIX_COMPILED_AGENT_CONFIG, KORTIX_HARNESS)"]
    SandboxEnv --> DaemonBoot["kortixd Daemon Startup [apps/kortix-sandbox-agent-server/src/main.ts:11]"]
```
Sources: `apps/api/src/projects/lib/session-runtime-env.ts:83-133`, `apps/api/src/projects/lib/compile-agent-config.ts:127-148`

---

## 4. Child Pages

For comprehensive technical documentation on the internal modules of `kortixd`, please proceed to the child pages:
- **[pi Harness & Turn Streaming](#4.1)** — Details on the pi runtime execution, subagents, session-log journals, and turn relay WebSocket/HTTP handlers.
- **[Platform Tools & Managed Skills](#4.2)** — Details on `kortix_*` platform tools, starter managed skills, and embedded template assets.

---

