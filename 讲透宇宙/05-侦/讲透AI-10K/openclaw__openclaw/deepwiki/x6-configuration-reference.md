<!-- source: DeepWiki mcp.deepwiki.com · repo openclaw/openclaw · extra page Configuration Reference · fetched 2026-11-19 -->

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config/test-lines-allocations/twilio-account-recording.txt](config/test-lines-allocations/twilio-account-recording.txt)
- [config/test-lines-allocations/voice-call-generation-failure-136847.txt](config/test-lines-allocations/voice-call-generation-failure-136847.txt)
- [docs/.generated/config-baseline.counts.json](docs/.generated/config-baseline.counts.json)
- [docs/.generated/config-baseline.sha256](docs/.generated/config-baseline.sha256)
- [docs/plugins/voice-call/configuration.md](docs/plugins/voice-call/configuration.md)
- [docs/plugins/voice-call/tts-and-inbound-calls.md](docs/plugins/voice-call/tts-and-inbound-calls.md)
- [docs/tools/browser-control.md](docs/tools/browser-control.md)
- [extensions/browser/src/browser/evaluate-source.ts](extensions/browser/src/browser/evaluate-source.ts)
- [extensions/browser/src/browser/page-function-runtime.ts](extensions/browser/src/browser/page-function-runtime.ts)
- [extensions/browser/src/browser/pw-tools-core.interactions.navigation-guard.test.ts](extensions/browser/src/browser/pw-tools-core.interactions.navigation-guard.test.ts)
- [extensions/browser/src/browser/pw-tools-core.last-file-chooser-arm-wins.test.ts](extensions/browser/src/browser/pw-tools-core.last-file-chooser-arm-wins.test.ts)
- [extensions/browser/src/browser/pw-tools-core.screenshots-element-selector.test.ts](extensions/browser/src/browser/pw-tools-core.screenshots-element-selector.test.ts)
- [extensions/matrix/src/matrix/delivery-plan.test.ts](extensions/matrix/src/matrix/delivery-plan.test.ts)
- [extensions/matrix/src/matrix/delivery-plan.ts](extensions/matrix/src/matrix/delivery-plan.ts)
- [extensions/nextcloud-talk/src/inbound-media.behavior.test.ts](extensions/nextcloud-talk/src/inbound-media.behavior.test.ts)
- [extensions/nextcloud-talk/src/inbound-media.test-fixtures.ts](extensions/nextcloud-talk/src/inbound-media.test-fixtures.ts)
- [extensions/slack/src/actions.ts](extensions/slack/src/actions.ts)
- [extensions/voice-call/index.test.ts](extensions/voice-call/index.test.ts)
- [extensions/voice-call/index.ts](extensions/voice-call/index.ts)
- [extensions/voice-call/openclaw.plugin.json](extensions/voice-call/openclaw.plugin.json)
- [extensions/voice-call/src/cli-command-io.ts](extensions/voice-call/src/cli-command-io.ts)
- [extensions/voice-call/src/config.test.ts](extensions/voice-call/src/config.test.ts)
- [extensions/voice-call/src/config.ts](extensions/voice-call/src/config.ts)
- [extensions/voice-call/src/http-headers.ts](extensions/voice-call/src/http-headers.ts)
- [extensions/voice-call/src/manager/lookup.ts](extensions/voice-call/src/manager/lookup.ts)
- [extensions/voice-call/src/manager/timer-delays.ts](extensions/voice-call/src/manager/timer-delays.ts)
- [extensions/voice-call/src/providers/shared/call-status.ts](extensions/voice-call/src/providers/shared/call-status.ts)
- [extensions/voice-call/src/providers/telnyx.ts](extensions/voice-call/src/providers/telnyx.ts)
- [extensions/voice-call/src/providers/twilio.ts](extensions/voice-call/src/providers/twilio.ts)
- [extensions/voice-call/src/realtime-agent-context.ts](extensions/voice-call/src/realtime-agent-context.ts)
- [extensions/voice-call/src/response-generator.test.ts](extensions/voice-call/src/response-generator.test.ts)
- [extensions/voice-call/src/response-generator.ts](extensions/voice-call/src/response-generator.ts)
- [extensions/voice-call/src/response-model.test.ts](extensions/voice-call/src/response-model.test.ts)
- [extensions/voice-call/src/response-model.ts](extensions/voice-call/src/response-model.ts)
- [extensions/voice-call/src/runtime.test.ts](extensions/voice-call/src/runtime.test.ts)
- [extensions/voice-call/src/runtime.ts](extensions/voice-call/src/runtime.ts)
- [extensions/voice-call/src/webhook.auto-response.lifecycle.test.ts](extensions/voice-call/src/webhook.auto-response.lifecycle.test.ts)
- [extensions/voice-call/src/webhook.test.ts](extensions/voice-call/src/webhook.test.ts)
- [extensions/voice-call/src/webhook.ts](extensions/voice-call/src/webhook.ts)
- [packages/ai/src/providers/openai-chatgpt-responses-streaming.test.ts](packages/ai/src/providers/openai-chatgpt-responses-streaming.test.ts)
- [packages/ai/src/providers/openai-completions-structured-content-parity.test.ts](packages/ai/src/providers/openai-completions-structured-content-parity.test.ts)
- [packages/memory-host-sdk/src/host/embedding-chunk-limits.test.ts](packages/memory-host-sdk/src/host/embedding-chunk-limits.test.ts)
- [packages/memory-host-sdk/src/host/embeddings-remote-client.test.ts](packages/memory-host-sdk/src/host/embeddings-remote-client.test.ts)
- [packages/memory-host-sdk/src/host/internal.test.ts](packages/memory-host-sdk/src/host/internal.test.ts)
- [packages/memory-host-sdk/src/host/memory-schema.test.ts](packages/memory-host-sdk/src/host/memory-schema.test.ts)
- [packages/memory-host-sdk/src/host/read-file-manager-compat.test.ts](packages/memory-host-sdk/src/host/read-file-manager-compat.test.ts)
- [packages/memory-host-sdk/src/host/session-files-reset-revision.test.ts](packages/memory-host-sdk/src/host/session-files-reset-revision.test.ts)
- [packages/memory-host-sdk/src/host/session-files.windows-ownership.test.ts](packages/memory-host-sdk/src/host/session-files.windows-ownership.test.ts)
- [packages/sdk/src/index.test.ts](packages/sdk/src/index.test.ts)
- [src/agents/agent-hooks/compaction-safeguard.test.ts](src/agents/agent-hooks/compaction-safeguard.test.ts)
- [src/agents/subagents/registry/subagent-registry-pressure.test.ts](src/agents/subagents/registry/subagent-registry-pressure.test.ts)
- [src/agents/worktrees/service.acceleration.test.ts](src/agents/worktrees/service.acceleration.test.ts)
- [src/channels/plugins/outbound/interactive.test.ts](src/channels/plugins/outbound/interactive.test.ts)
- [src/cli/update-cli/update-command-service-plan.test.ts](src/cli/update-cli/update-command-service-plan.test.ts)

</details>



This page provides a comprehensive technical reference for all configuration keys available in the OpenClaw gateway configuration file (`~/.openclaw/openclaw.json`). It details key paths, data types, default values, validation constraints, and explains the functional effects of each key organized by subsystem. Configuration is stored in JSON5 format and validated using Zod schemas, ensuring correctness at runtime and enabling dynamic loading and hot reloads.

---

## Configuration Architecture and Loading Flow

OpenClaw processes configuration data through a rigorous ingestion and validation pipeline. Configuration originates from JSON5 config files (`openclaw.json`), environment variables (including dynamically injected `env.vars` overrides), and secret stores. These inputs are passed through the validation engine implemented with Zod schemas defined mainly in `src/config/zod-schema.js`, supported by root support modules in `src/config/zod-schema.root-support.ts`. Validation is performed at runtime by the function `validateConfigObjectRaw` [src/config/validation.ts](). The validated configuration is then exposed via high-level APIs for use by CLI, Control UI, and internal subsystems.

**Configuration Ingestion Pipeline:**

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigFile["openclaw.json \"JSON5 configuration\""]
        EnvVars["Process Environment & env.vars Overrides"]
    end
    
    subgraph "CodeEntitySpace"
        OpenClawSchema["OpenClawSchema Zod Schema [src/config/zod-schema.js]()"]
        RootSupport["Root Support Modules [src/config/zod-schema.root-support.ts]()"]
        ValidationEngine["validateConfigObjectRaw() [src/config/validation.ts]()"]
        SchemaCore["buildConfigSchemaCore() [src/config/schema.ts]()"]
    end

    ConfigFile --> ValidationEngine
    EnvVars --> ValidationEngine
    ValidationEngine --> OpenClawSchema
    OpenClawSchema --> RootSupport
    RootSupport --> SchemaCore
```
Sources: [src/config/validation.ts](), [src/config/schema.ts](), [src/config/zod-schema.root-support.ts:1-182]()

---

## Infrastructure & Environment Subsystem

This subsystem governs system-level behaviors, environment variable loading, secret management, audit logging, and telemetry.

| Key Path | Type | Default | Effect & Notes |
|---|---|---|---|
| `logging.level` | `enum` | `"info"` | Sets the primary logging severity threshold. Possible values: `"silent" | "fatal" | "error" | "warn" | "info" | "debug" | "trace"` [src/config/zod-schema.root-support.ts:102-110](). |
| `secrets.egressProxy.enabled` | `boolean` | `false` | Enables the gateway-owned secret egress proxy that substitutes secrets at outbound request time [src/config/zod-schema.core.ts:154-157](). Restart required after change. |
| `secrets.egressProxy.allowedHosts` | `string[]` | `undefined` | List of exact hostnames allowed for egress proxy traffic. An empty list permits only bound or bypass hosts [src/config/zod-schema.core.ts:157-157](). |
| `security.audit.suppressions` | `object[]` | `undefined` | Suppress specific security audit checks by ID to ignore or defer findings [src/config/zod-schema.root-support.ts:45-58](). |
| `security.installPolicy.enabled` | `boolean` | `undefined` | Enables guardrail policies controlling skill and plugin installation [src/config/zod-schema.root-support.ts:59-61](). |

Sources: [src/config/zod-schema.root-support.ts:43-117](), [src/config/zod-schema.core.ts:152-179]()

---

## Gateway & Identity Subsystem

Controls gateway binding parameters, client authentication, Control UI preferences, and remote connection configuration.

| Key Path | Type | Default | Effect & Notes |
|---|---|---|---|
| `remote.url` | `string` | `undefined` | URL of the remote Gateway when operating in client or remote mode [src/config/zod-schema.root-support.ts:25-25](). |
| `remote.transport` | `enum` | `undefined` | Transport protocol for the remote connection. Allowed values: `"ssh"`, `"direct"` [src/config/zod-schema.root-support.ts:27-27](). |
| `remote.remotePort` | `number` | `undefined` | TCP port number used to connect to the remote gateway [src/config/zod-schema.root-support.ts:29-29](). |
| `remote.token` | `secret` | `undefined` | Authentication token for remote gateway authentication [src/config/zod-schema.root-support.ts:31-31](). |
| `remote.password` | `secret` | `undefined` | Password authentication for remote gateway [src/config/zod-schema.root-support.ts:33-33](). |

Sources: [src/config/zod-schema.root-support.ts:24-42]()

---

## Agent Runtime & Tools Subsystem

Defines agent runtime parameters such as prompt context limits, model overrides, tool policy settings, and plugin entry configurations.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        MemoryCfg["memory.* \"Configuration\""]
        PluginEntryCfg["plugins.<id>.* \"Plugin Config\""]
        SkillEntryCfg["skills.<id>.* \"Skill Config\""]
    end
    
    subgraph "CodeEntitySpace"
        MemorySchema["MemorySchema [src/config/zod-schema.root-support.ts]()"]
        PluginEntrySchema["PluginEntrySchema [src/config/zod-schema.root-support.ts]()"]
        SkillEntrySchema["SkillEntrySchema [src/config/zod-schema.root-support.ts]()"]
        ToolsSchema["ToolsSchema [src/config/schema.test.ts]()"]
    end
    
    MemoryCfg --> MemorySchema
    PluginEntryCfg --> PluginEntrySchema
    SkillEntryCfg --> SkillEntrySchema
```
Sources: [src/config/zod-schema.root-support.ts](), [src/config/schema.test.ts:8-9]()

| Key Path | Type | Default | Effect & Notes |
|---|---|---|---|
| `memory.citations` | `enum` | `undefined` | Controls citation inclusion in memory search results. Allowed values: `"auto"`, `"on"`, `"off"` [src/config/zod-schema.root-support.ts:114-114](). |
| `memory.search` | `object` | `{}` | Configures memory search backend and corpus preferences [src/config/zod-schema.root-support.ts:115-115](). |
| `plugins.<id>.hooks.allowPromptInjection` | `boolean` | `undefined` | Allows or disables prompt injection by the plugin's `before_prompt_build` hook [src/config/zod-schema.root-support.ts:141-144](). |
| `plugins.<id>.hooks.allowConversationAccess` | `boolean` | `undefined` | Controls plugin hook access to raw conversation data [src/config/zod-schema.root-support.ts:145-151](). |
| `skills.<id>.enabled` | `boolean` | `undefined` | Enables or disables the skill without removing it from disk [src/config/zod-schema.root-support.ts:128-130](). |
| `skills.<id>.apiKey` | `secret` | `undefined` | Optional secret passed to skill runtime environment [src/config/zod-schema.root-support.ts:131-132](). |

Sources: [src/config/zod-schema.root-support.ts:112-182](), [src/config/schema.test.ts:8-9]()

---

## Messaging, MCP & Automation Subsystem

Covers configuration keys related to messaging channels, Model Context Protocol servers, access control groups, and background automation services.

| Key Path | Type | Default | Effect & Notes |
|---|---|---|---|
| `mcp.servers.<name>` | `object` | `undefined` | Configuration block describing a named MCP (Model Context Protocol) server for agent communication [src/config/zod-schema.root-support.ts:4-4](). |
| `accessGroups.<name>` | `object` | `undefined` | Defines access rules for audience and message sender permissions for channels [src/config/zod-schema.root-support.ts:84-100](). |

Sources: [src/config/zod-schema.root-support.ts:4-5](), [src/config/zod-schema.root-support.ts:84-100]()

---

## Subsystem Runtime & API Usage Summary

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        ConfigFile["~/.openclaw/openclaw.json \"Config File\""]
        EnvVars["Process Environment Variables"]
        Secrets["Secrets & Encrypted Keys"]
    end

    subgraph "CodeEntitySpace"
        ZodSchemaCore["OpenClawSchema [src/config/zod-schema.js]()"]
        RootSupport["RootSupport [src/config/zod-schema.root-support.ts]()"]
        Validation["validateConfigObjectRaw() [src/config/validation.ts]()"]
    end

    subgraph "CodeEntitySpace"
        Gateway["Gateway Config API [src/gateway/config.ts]()"]
        Agents["Agent Runtime Config [src/agents/bootstrap-budget.ts]()"]
        Tools["Tool Config [src/tools/tool-registry.ts]()"]
        Channels["Channel Config [src/channels/manager.ts]()"]
        Security["Security Config [src/security/audit.ts]()"]
    end

    ConfigFile --> Validation
    EnvVars --> Validation
    Secrets --> Validation
    Validation --> ZodSchemaCore
    ZodSchemaCore --> RootSupport
    RootSupport --> Gateway
    RootSupport --> Agents
    RootSupport --> Tools
    RootSupport --> Channels
    RootSupport --> Security
```
Sources: [src/config/schema.test.ts:7-9](), [src/config/zod-schema.root-support.ts:1-182](), [src/config/validation.ts]()

---

## Detailed Notes

- **Schema Labels and Help Text**: User-facing labels and descriptive help strings for configuration fields are defined in `src/config/schema.labels.ts` and `src/config/schema.help.core.ts` respectively, enabling UI builders and documentation consumers to display meaningful names and explanations.
- **Validation**: The central validation function `validateConfigObjectRaw` [src/config/validation.ts]() enforces field types, allowed enums, secrets redaction, and default population.
- **Hot Reload**: OpenClaw supports dynamic configuration reload without restart, refreshing internal state on-the-fly based on updated file or environment changes.
- **Configuration Defaults**: Defaults are embedded in the type schemas; omitted fields automatically fall back using Zod's `.default()` literals.

Sources: [src/config/schema.labels.ts](), [src/config/schema.help.core.ts](), [src/config/validation.ts]()

---

