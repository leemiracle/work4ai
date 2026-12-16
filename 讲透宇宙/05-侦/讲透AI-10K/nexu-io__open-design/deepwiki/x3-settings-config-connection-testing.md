<!-- source: DeepWiki mcp.deepwiki.com · repo nexu-io/open-design · extra page Settings, Config & Connection Testing · fetched 2026-11-19 -->

# Settings, Config & Connection Testing

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [apps/daemon/src/app-config.ts](apps/daemon/src/app-config.ts)
- [apps/daemon/src/byok-tools.ts](apps/daemon/src/byok-tools.ts)
- [apps/daemon/src/codex-config-normalize.ts](apps/daemon/src/codex-config-normalize.ts)
- [apps/daemon/src/connectionTest.ts](apps/daemon/src/connectionTest.ts)
- [apps/daemon/src/media/index.ts](apps/daemon/src/media/index.ts)
- [apps/daemon/src/media/models.ts](apps/daemon/src/media/models.ts)
- [apps/daemon/src/routes/chat.ts](apps/daemon/src/routes/chat.ts)
- [apps/daemon/src/runtimes/auth.ts](apps/daemon/src/runtimes/auth.ts)
- [apps/daemon/tests/aihubmix-asset-ssrf.test.ts](apps/daemon/tests/aihubmix-asset-ssrf.test.ts)
- [apps/daemon/tests/app-config.test.ts](apps/daemon/tests/app-config.test.ts)
- [apps/daemon/tests/artifacts/create.test.ts](apps/daemon/tests/artifacts/create.test.ts)
- [apps/daemon/tests/asset-ssrf-loopback.test.ts](apps/daemon/tests/asset-ssrf-loopback.test.ts)
- [apps/daemon/tests/byok-tools.test.ts](apps/daemon/tests/byok-tools.test.ts)
- [apps/daemon/tests/codex-config-normalize.test.ts](apps/daemon/tests/codex-config-normalize.test.ts)
- [apps/daemon/tests/codex-provider-env-key.test.ts](apps/daemon/tests/codex-provider-env-key.test.ts)
- [apps/daemon/tests/connection-test.test.ts](apps/daemon/tests/connection-test.test.ts)
- [apps/daemon/tests/delete-cancels-active-runs.test.ts](apps/daemon/tests/delete-cancels-active-runs.test.ts)
- [apps/daemon/tests/media-minimax-image.test.ts](apps/daemon/tests/media-minimax-image.test.ts)
- [apps/daemon/tests/media/openai-compatible-providers.test.ts](apps/daemon/tests/media/openai-compatible-providers.test.ts)
- [apps/daemon/tests/media/openrouter.test.ts](apps/daemon/tests/media/openrouter.test.ts)
- [apps/daemon/tests/media/senseaudio-image.test.ts](apps/daemon/tests/media/senseaudio-image.test.ts)
- [apps/daemon/tests/media/senseaudio.test.ts](apps/daemon/tests/media/senseaudio.test.ts)
- [apps/daemon/tests/media/vela.test.ts](apps/daemon/tests/media/vela.test.ts)
- [apps/daemon/tests/proxy-routes.test.ts](apps/daemon/tests/proxy-routes.test.ts)
- [apps/daemon/tests/runtimes/auth-probe-4456.test.ts](apps/daemon/tests/runtimes/auth-probe-4456.test.ts)
- [apps/web/src/components/SettingsDialog.tsx](apps/web/src/components/SettingsDialog.tsx)
- [apps/web/src/state/config.ts](apps/web/src/state/config.ts)
- [apps/web/src/styles/workspace/artifacts.css](apps/web/src/styles/workspace/artifacts.css)
- [apps/web/src/types.ts](apps/web/src/types.ts)
- [apps/web/tests/components/SettingsDialog.execution.test.tsx](apps/web/tests/components/SettingsDialog.execution.test.tsx)
- [apps/web/tests/components/SettingsDialog.test.ts](apps/web/tests/components/SettingsDialog.test.ts)
- [apps/web/tests/state/config.test.ts](apps/web/tests/state/config.test.ts)
- [docs/wsl-setup.md](docs/wsl-setup.md)
- [packages/contracts/src/api/app-config.ts](packages/contracts/src/api/app-config.ts)
- [packages/contracts/src/api/connectionTest.ts](packages/contracts/src/api/connectionTest.ts)
- [packages/contracts/tests/connection-test.test.ts](packages/contracts/tests/connection-test.test.ts)

</details>



This page covers the architecture, state management, persistence, validation, and connectivity testing subsystems for user preferences and provider configurations in Open Design. It details the `SettingsDialog` UI orchestration, Bring-Your-Own-Key (BYOK) provider presets, per-agent CLI environment overrides, client-side and daemon-side configuration persistence and migration schemas, SSRF-safe base URL validation, and live connection test routines.

---

## 1. SettingsDialog UI & Configuration Sections

The settings interface is hosted within `apps/web/src/components/SettingsDialog.tsx` [apps/web/src/components/SettingsDialog.tsx:1-40]() and provides a modular workspace for configuring connection parameters, model selections, local CLI tools, integrations, privacy preferences, notifications, and lab features. 

The dialog partitions options into logical tabs and collapsible sections, synchronizing local edits to both browser state (`localStorage`) and the daemon's persistent configuration file via `syncConfigToDaemon` [apps/web/src/state/config.ts:88-90]().

### Architecture: Settings Subsystems to Code Entities
The following diagram maps high-level configuration domains to their implementing React components and state modules.

```mermaid
graph TD
  SettingsDialog["SettingsDialog.tsx"] --> ApiPanel["API & BYOK Presets"]
  SettingsDialog --> CliPanel["Per-Agent CLI Env"]
  SettingsDialog --> ConfigState["apps/web/src/state/config.ts"]
  SettingsDialog --> DaemonConfig["apps/daemon/src/app-config.ts"]
  SettingsDialog --> ConnectionTest["apps/daemon/src/connectionTest.ts"]

  ApiPanel --> KnownProviders["KNOWN_PROVIDERS Registry"]
  CliPanel --> AgentEnvPrefs["AgentCliEnvPrefs"]
  ConfigState --> LocalStorageStore["localStorage: open-design:config"]
  DaemonConfig --> AppConfigJson["app-config.json"]
  ConnectionTest --> ValidateBaseUrl["validateBaseUrlResolved"]

  subsystem["Code Entity Space"]
  style subsystem fill:none,stroke:none
```
*Sources: [apps/web/src/components/SettingsDialog.tsx:1-193](), [apps/web/src/state/config.ts:1-116](), [apps/daemon/src/app-config.ts:1-179](), [apps/daemon/src/connectionTest.ts:1-159]()*

---

## 2. BYOK Provider Presets & Model Discovery

Open Design ships with a predefined catalog of well-known API providers under `KNOWN_PROVIDERS` and `BYOK_PROVIDER_PRESETS` in `apps/web/src/state/config.ts` [apps/web/src/state/config.ts:78-142](). Each entry defines provider metadata, supported API protocols (`anthropic`, `openai`, `azure`, `google`, `ollama`, `senseaudio`, `aihubmix`, `bedrock`), default base URLs, and curated preferred models.

### Provider Catalog Structure
* **Gateways**: Supports distinct endpoints for multi-gateway providers (e.g., Anthropic-compatible versus OpenAI-compatible endpoints for DeepSeek and MiniMax) [apps/web/src/state/config.ts:142-189]().
* **Model Discovery**: Dynamic model catalog fetching through `fetchProviderModels` [apps/web/src/components/SettingsDialog.tsx:135-135](), allowing users to query live provider models or fall back to static preference lists.
* **Credentials**: Sanitization and secure handling of API keys, storing masked key tails (`apiKeyTail`) while preserving underlying secrets for active requests [apps/web/tests/state/config.test.ts:134-146]().

*Sources: [apps/web/src/state/config.ts:78-189](), [apps/web/src/components/SettingsDialog.tsx:131-140](), [apps/web/tests/state/config.test.ts:115-146]()*

---

## 3. Per-Agent CLI Environment Overrides

Local CLI agents spawned by the daemon (such as `claude`, `codex`, `opencode`, and others) can accept custom runtime environments via `agentCliEnv` and `agentCliEnvIntent` [apps/daemon/src/app-config.ts:85-86](). 

### Environment Variable Isolation
* **Allowlists**: Only explicit environment variables permitted by the daemon preference schema are injected into the child process launch environment.
* **Intent Tracking**: `agentCliEnvIntent` records whether API-key overrides were deliberately configured, preventing legacy proxy-only keys from accidentally activating CLI authentication without an explicit base URL or override flag [apps/daemon/src/app-config.ts:9-18]().
* **Persistence**: Saved via `PUT /api/app-config` and written directly to `<dataDir>/app-config.json` by `apps/daemon/src/app-config.ts` [apps/daemon/src/app-config.ts:1-15]().

```mermaid
sequenceDiagram
  participant User as "SettingsDialog.tsx"
  participant WebState as "config.ts"
  participant DaemonApi as "Daemon /api/app-config"
  participant AppConfigStorage as "app-config.json"

  User->>WebState: "Modify agentCliEnv or CLI key override"
  WebState->>DaemonApi: "PUT /api/app-config (agentCliEnv, agentCliEnvIntent)"
  DaemonApi->>AppConfigStorage: "writeAppConfig(dataDir, prefs)"
  AppConfigStorage-->>DaemonApi: "Persistence confirmed"
  DaemonApi-->>WebState: "200 OK"
```
*Sources: [apps/daemon/src/app-config.ts:1-179](), [apps/web/src/state/config.ts:154-196](), [apps/web/src/components/SettingsDialog.tsx:1-40]()*

---

## 4. App Config Persistence & Migration

Configuration management is split between client-side persistence (`localStorage` with key `open-design:config`) [apps/web/src/state/config.ts:26-27]() and server-side daemon persistence (`app-config.json` inside the `.od` runtime directory or `OD_DATA_DIR`) [apps/daemon/src/app-config.ts:5-177]().

### Migration Versioning
* **Config Migration Version**: `CONFIG_MIGRATION_VERSION = 3` ensures legacy formats (such as outdated default accent colors or deprecated secure BYOK keys) are automatically cleaned up or migrated on startup [apps/web/src/state/config.ts:27-40]().
* **Daemon Read/Write Validation**: `readAppConfig` filters out unknown keys, invalid scalar values, and malformed structures, falling back safely to default telemetry preferences without crashing the daemon process [apps/daemon/tests/app-config.test.ts:42-140]().

*Sources: [apps/web/src/state/config.ts:1-116](), [apps/daemon/src/app-config.ts:1-179](), [apps/daemon/tests/app-config.test.ts:42-140]()*

---

## 5. Connection Testing & SSRF-Safe Base URL Validation

To verify settings without committing a full generation run, the daemon exposes connection testing utilities (`testProviderConnection` and `testAgentConnection`) [apps/daemon/src/connectionTest.ts:1-15](). 

### SSRF Protection & Base URL Validation
Base URLs supplied by users are validated synchronously and asynchronously through `validateBaseUrl` [packages/contracts/src/api/connectionTest.ts:167-174]() and `validateBaseUrlResolved` [apps/daemon/src/connectionTest.ts:137-142]():
* **Default-Deny Internal IP Blocklist**: Blocks requests targeting private IP spaces (`10.0.0.0/8`, `172.16.0.0/12`, `192.168.0.0/16`, link-local, loopback-mapped variants) unless explicitly exempted [packages/contracts/src/api/connectionTest.ts:59-116]().
* **Loopback Carve-Out**: Loopback addresses (such as Ollama or local gateways at `127.0.0.1` or `localhost`) are permitted for user-configured provider endpoints, but can be strictly forbidden for asset downloads via `forbidLoopback` [packages/contracts/src/api/connectionTest.ts:158-164]().
* **DNS Rebinding Defense**: `validateBaseUrlResolved` performs a live DNS lookup and validates every resolved IP address against the blocklist, preventing DNS-rebinding attacks from silently routing requests to internal infrastructure [apps/daemon/src/connectionTest.ts:104-159]().

*Sources: [apps/daemon/src/connectionTest.ts:1-159](), [packages/contracts/src/api/connectionTest.ts:1-174](), [apps/daemon/tests/connection-test.test.ts:1-50]()*

---

