<!-- source: DeepWiki mcp.deepwiki.com · repo pingdotgg/t3code · extra page Built-in Provider Drivers · fetched 2026-11-19 -->

# Built-in Provider Drivers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/readme/hero.webp](.github/readme/hero.webp)
- [README.md](README.md)
- [apps/server/scripts/record-cursor-agent-sdk-replay-fixture.ts](apps/server/scripts/record-cursor-agent-sdk-replay-fixture.ts)
- [apps/server/src/orchestration-v2/Adapters/AntigravityAdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/AntigravityAdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/AntigravityAdapterV2.ts](apps/server/src/orchestration-v2/Adapters/AntigravityAdapterV2.ts)
- [apps/server/src/orchestration-v2/Adapters/CursorAdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/CursorAdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/Adapters/OpenCode2AdapterV2.test.ts](apps/server/src/orchestration-v2/Adapters/OpenCode2AdapterV2.test.ts)
- [apps/server/src/orchestration-v2/Adapters/OpenCode2AdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/OpenCode2AdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/Adapters/OpenCodeAdapterV2.testkit.ts](apps/server/src/orchestration-v2/Adapters/OpenCodeAdapterV2.testkit.ts)
- [apps/server/src/orchestration-v2/ProjectCommands.test.ts](apps/server/src/orchestration-v2/ProjectCommands.test.ts)
- [apps/server/src/orchestration-v2/ProjectStore.test.ts](apps/server/src/orchestration-v2/ProjectStore.test.ts)
- [apps/server/src/orchestration-v2/ProjectStore.ts](apps/server/src/orchestration-v2/ProjectStore.ts)
- [apps/server/src/orchestration-v2/ProviderEventIngestor.test.ts](apps/server/src/orchestration-v2/ProviderEventIngestor.test.ts)
- [apps/server/src/orchestration-v2/ProviderEventIngestor.ts](apps/server/src/orchestration-v2/ProviderEventIngestor.ts)
- [apps/server/src/orchestration-v2/RuntimePolicy.test.ts](apps/server/src/orchestration-v2/RuntimePolicy.test.ts)
- [apps/server/src/orchestration-v2/ThreadMessageIntake.test.ts](apps/server/src/orchestration-v2/ThreadMessageIntake.test.ts)
- [apps/server/src/orchestration-v2/ThreadMessageIntake.ts](apps/server/src/orchestration-v2/ThreadMessageIntake.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/message_steering/pi_output.ts](apps/server/src/orchestration-v2/testkit/fixtures/message_steering/pi_output.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/message_steering/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/message_steering/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/multi_turn/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/multi_turn/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/pi_compaction/output.ts](apps/server/src/orchestration-v2/testkit/fixtures/pi_compaction/output.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/pi_compaction/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/pi_compaction/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/provider_thread_resume/pi_output.ts](apps/server/src/orchestration-v2/testkit/fixtures/provider_thread_resume/pi_output.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/provider_thread_resume/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/provider_thread_resume/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/simple/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/simple/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback/pi_output.ts](apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback/pi_output.ts)
- [apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback_after_stop/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/thread_rollback_after_stop/pi_transcript.ndjson)
- [apps/server/src/orchestration-v2/testkit/fixtures/turn_interrupt_mid_tool/pi_transcript.ndjson](apps/server/src/orchestration-v2/testkit/fixtures/turn_interrupt_mid_tool/pi_transcript.ndjson)
- [apps/server/src/provider/AntigravityInstallation.test.ts](apps/server/src/provider/AntigravityInstallation.test.ts)
- [apps/server/src/provider/AntigravityInstallation.ts](apps/server/src/provider/AntigravityInstallation.ts)
- [apps/server/src/provider/AntigravityProvider.test.ts](apps/server/src/provider/AntigravityProvider.test.ts)
- [apps/server/src/provider/AntigravityProvider.ts](apps/server/src/provider/AntigravityProvider.ts)
- [apps/server/src/provider/Drivers/AntigravityDriver.test.ts](apps/server/src/provider/Drivers/AntigravityDriver.test.ts)
- [apps/server/src/provider/Drivers/AntigravityDriver.ts](apps/server/src/provider/Drivers/AntigravityDriver.ts)
- [apps/server/src/provider/Drivers/ClaudeMaintenance.test.ts](apps/server/src/provider/Drivers/ClaudeMaintenance.test.ts)
- [apps/server/src/provider/Drivers/ClaudeMaintenance.ts](apps/server/src/provider/Drivers/ClaudeMaintenance.ts)
- [apps/server/src/provider/ProviderHostLive.ts](apps/server/src/provider/ProviderHostLive.ts)
- [apps/server/src/provider/acp/AntigravityAcpSupport.test.ts](apps/server/src/provider/acp/AntigravityAcpSupport.test.ts)
- [apps/server/src/provider/acp/AntigravityAcpSupport.ts](apps/server/src/provider/acp/AntigravityAcpSupport.ts)
- [apps/server/src/provider/acp/AntigravityClientFiles.ts](apps/server/src/provider/acp/AntigravityClientFiles.ts)
- [apps/server/src/provider/acp/AntigravityProtocol.test.ts](apps/server/src/provider/acp/AntigravityProtocol.test.ts)
- [apps/server/src/provider/acp/AntigravityProtocol.ts](apps/server/src/provider/acp/AntigravityProtocol.ts)
- [apps/server/src/provider/acp/AntigravitySessionFiles.test.ts](apps/server/src/provider/acp/AntigravitySessionFiles.test.ts)
- [apps/server/src/provider/acp/AntigravitySessionFiles.ts](apps/server/src/provider/acp/AntigravitySessionFiles.ts)
- [apps/server/src/provider/antigravityAuthSupport.test.ts](apps/server/src/provider/antigravityAuthSupport.test.ts)
- [apps/server/src/provider/antigravityAuthSupport.ts](apps/server/src/provider/antigravityAuthSupport.ts)
- [apps/server/src/provider/antigravityRelease.ts](apps/server/src/provider/antigravityRelease.ts)
- [apps/server/src/provider/claudeUsageLimits.test.ts](apps/server/src/provider/claudeUsageLimits.test.ts)
- [apps/server/src/provider/claudeUsageLimits.ts](apps/server/src/provider/claudeUsageLimits.ts)
- [apps/server/src/provider/providerMaintenanceRunner.test.ts](apps/server/src/provider/providerMaintenanceRunner.test.ts)
- [apps/server/src/provider/providerMaintenanceRunner.ts](apps/server/src/provider/providerMaintenanceRunner.ts)
- [apps/server/src/provider/testUtils/providerRegistryMock.ts](apps/server/src/provider/testUtils/providerRegistryMock.ts)
- [apps/web/src/components/ProviderUpdateLaunchNotification.logic.test.ts](apps/web/src/components/ProviderUpdateLaunchNotification.logic.test.ts)
- [apps/web/src/components/ProviderUpdateLaunchNotification.logic.ts](apps/web/src/components/ProviderUpdateLaunchNotification.logic.ts)
- [docs/README.md](docs/README.md)
- [docs/internals/adding-a-provider.md](docs/internals/adding-a-provider.md)
- [docs/internals/providers.md](docs/internals/providers.md)
- [docs/user/cursor.md](docs/user/cursor.md)
- [docs/user/install.md](docs/user/install.md)
- [docs/user/providers-antigravity.md](docs/user/providers-antigravity.md)
- [docs/user/providers-opencode.md](docs/user/providers-opencode.md)
- [docs/user/secrets-1password-connect.md](docs/user/secrets-1password-connect.md)
- [docs/user/secrets-1password-service-account.md](docs/user/secrets-1password-service-account.md)
- [docs/user/secrets.md](docs/user/secrets.md)
- [packages/contracts/src/orchestrationProject.ts](packages/contracts/src/orchestrationProject.ts)
- [packages/provider-core/src/server/ProviderHost.ts](packages/provider-core/src/server/ProviderHost.ts)
- [packages/provider-core/src/server/ProviderLatestVersions.test.ts](packages/provider-core/src/server/ProviderLatestVersions.test.ts)
- [packages/provider-core/src/server/ProviderLatestVersions.ts](packages/provider-core/src/server/ProviderLatestVersions.ts)
- [packages/provider-core/src/server/maintenance.ts](packages/provider-core/src/server/maintenance.ts)
- [packages/provider-core/src/server/maintenanceResolver.test.ts](packages/provider-core/src/server/maintenanceResolver.test.ts)
- [packages/provider-core/src/server/maintenanceResolver.ts](packages/provider-core/src/server/maintenanceResolver.ts)
- [packages/provider-core/src/server/managedProvider.test.ts](packages/provider-core/src/server/managedProvider.test.ts)
- [packages/provider-core/src/server/managedProvider.ts](packages/provider-core/src/server/managedProvider.ts)
- [packages/provider-core/src/server/snapshot.ts](packages/provider-core/src/server/snapshot.ts)
- [packages/provider-core/src/server/snapshotSettings.ts](packages/provider-core/src/server/snapshotSettings.ts)
- [packages/provider-core/src/server/usageLimits.test.ts](packages/provider-core/src/server/usageLimits.test.ts)
- [packages/provider-core/src/server/usageLimits.ts](packages/provider-core/src/server/usageLimits.ts)
- [packages/provider-cursor/package.json](packages/provider-cursor/package.json)
- [packages/provider-cursor/src/server/CursorAgentSdk.test.ts](packages/provider-cursor/src/server/CursorAgentSdk.test.ts)
- [packages/provider-cursor/src/server/CursorAgentSdk.ts](packages/provider-cursor/src/server/CursorAgentSdk.ts)
- [packages/provider-cursor/src/server/CursorSdk.test.ts](packages/provider-cursor/src/server/CursorSdk.test.ts)
- [packages/provider-cursor/src/server/CursorSdk.ts](packages/provider-cursor/src/server/CursorSdk.ts)
- [packages/provider-cursor/src/server/adapter.test.ts](packages/provider-cursor/src/server/adapter.test.ts)
- [packages/provider-cursor/src/server/adapter.ts](packages/provider-cursor/src/server/adapter.ts)
- [packages/provider-cursor/src/server/driver.test.ts](packages/provider-cursor/src/server/driver.test.ts)
- [packages/provider-cursor/src/server/driver.ts](packages/provider-cursor/src/server/driver.ts)
- [packages/provider-cursor/src/server/sdk.ts](packages/provider-cursor/src/server/sdk.ts)
- [packages/provider-cursor/src/server/sdkModel.test.ts](packages/provider-cursor/src/server/sdkModel.test.ts)
- [packages/provider-cursor/src/server/sdkModel.ts](packages/provider-cursor/src/server/sdkModel.ts)
- [packages/provider-cursor/src/server/textGeneration.test.ts](packages/provider-cursor/src/server/textGeneration.test.ts)
- [packages/provider-cursor/src/server/textGeneration.ts](packages/provider-cursor/src/server/textGeneration.ts)
- [packages/provider-grok/src/server/driver.test.ts](packages/provider-grok/src/server/driver.test.ts)
- [packages/provider-grok/src/server/driver.ts](packages/provider-grok/src/server/driver.ts)
- [packages/provider-muse/src/server/driver.ts](packages/provider-muse/src/server/driver.ts)
- [packages/provider-muse/src/server/maintenance.ts](packages/provider-muse/src/server/maintenance.ts)
- [packages/provider-opencode/src/server/OpenCodeRuntime.cliParsers.test.ts](packages/provider-opencode/src/server/OpenCodeRuntime.cliParsers.test.ts)
- [packages/provider-opencode/src/server/OpenCodeRuntime.environment.test.ts](packages/provider-opencode/src/server/OpenCodeRuntime.environment.test.ts)
- [packages/provider-opencode/src/server/OpenCodeRuntime.ts](packages/provider-opencode/src/server/OpenCodeRuntime.ts)
- [packages/provider-opencode/src/server/adapter.test.ts](packages/provider-opencode/src/server/adapter.test.ts)
- [packages/provider-opencode/src/server/adapter.ts](packages/provider-opencode/src/server/adapter.ts)
- [packages/provider-opencode/src/server/driver.test.ts](packages/provider-opencode/src/server/driver.test.ts)
- [packages/provider-opencode/src/server/driver.ts](packages/provider-opencode/src/server/driver.ts)
- [packages/provider-opencode/src/server/openCode2Catalog.test.ts](packages/provider-opencode/src/server/openCode2Catalog.test.ts)
- [packages/provider-opencode/src/server/openCode2Catalog.ts](packages/provider-opencode/src/server/openCode2Catalog.ts)
- [packages/provider-opencode/src/server/providerErrorMessage.ts](packages/provider-opencode/src/server/providerErrorMessage.ts)
- [packages/provider-opencode/src/server/status.test.ts](packages/provider-opencode/src/server/status.test.ts)
- [packages/provider-opencode/src/server/status.ts](packages/provider-opencode/src/server/status.ts)
- [packages/provider-opencode/src/server/textGeneration.test.ts](packages/provider-opencode/src/server/textGeneration.test.ts)
- [packages/provider-opencode/src/server/textGeneration.ts](packages/provider-opencode/src/server/textGeneration.ts)
- [packages/provider-opencode/src/server/toolItems.test.ts](packages/provider-opencode/src/server/toolItems.test.ts)
- [packages/provider-opencode/src/server/toolItems.ts](packages/provider-opencode/src/server/toolItems.ts)
- [packages/provider-opencode/src/server/usageLimits.ts](packages/provider-opencode/src/server/usageLimits.ts)
- [packages/provider-opencode/src/server/v2/OpenCode2Client.test.ts](packages/provider-opencode/src/server/v2/OpenCode2Client.test.ts)
- [packages/provider-opencode/src/server/v2/OpenCode2Client.ts](packages/provider-opencode/src/server/v2/OpenCode2Client.ts)
- [packages/provider-opencode/src/server/v2/OpenCode2Server.test.ts](packages/provider-opencode/src/server/v2/OpenCode2Server.test.ts)
- [packages/provider-opencode/src/server/v2/OpenCode2Server.ts](packages/provider-opencode/src/server/v2/OpenCode2Server.ts)
- [packages/provider-opencode/src/server/v2/adapter.ts](packages/provider-opencode/src/server/v2/adapter.ts)
- [packages/provider-opencode/src/server/v2/usageLimits.ts](packages/provider-opencode/src/server/v2/usageLimits.ts)
- [packages/provider-opencode/src/server/versionProbe.test.ts](packages/provider-opencode/src/server/versionProbe.test.ts)
- [packages/provider-opencode/src/server/versionProbe.ts](packages/provider-opencode/src/server/versionProbe.ts)
- [packages/provider-pi/src/server/adapter.test.ts](packages/provider-pi/src/server/adapter.test.ts)
- [packages/provider-pi/src/server/adapter.ts](packages/provider-pi/src/server/adapter.ts)
- [packages/provider-pi/src/server/driver.ts](packages/provider-pi/src/server/driver.ts)
- [packages/shared/src/nodeRuntime.ts](packages/shared/src/nodeRuntime.ts)
- [patches/@cursor__sdk@1.3.1.patch](patches/@cursor__sdk@1.3.1.patch)
- [scripts/scenarios/volta-script-shim-offers-volta-update.e2e.ts](scripts/scenarios/volta-script-shim-offers-volta-update.e2e.ts)

</details>



This page details the implementation of built-in AI provider drivers within the T3Code backend server. These drivers act as protocol adapters, translating T3Code's internal orchestration contracts into specific API calls, JSON-RPC protocols, and process management routines for various AI models and agent runtimes. The drivers covered include Claude, Codex, Cursor, Grok, OpenCode, Muse, Pi, Kiro, and Antigravity.

## Purpose and Scope

The backend provider architecture provides a generalized driver specification (`ProviderDriver`) that decouples core orchestration workflows from underlying vendor APIs and CLIs. Each driver encapsulates configuration schemas, session initializers, capability definitions, skill discovery mechanisms, usage readers, model manifests, and maintenance resolvers.

Sources:
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:97-105]()
- [packages/provider-pi/src/server/adapter.ts:105-180]()
- [packages/provider-opencode/src/server/v2/adapter.ts:128-195]()

---

## Provider Driver Architecture Overview

The T3Code server uses a modular multi-provider architecture that routes orchestration turns and state updates to specific vendor drivers via instance factories and the `ProviderRegistry`. Each driver implements capability probes, session management, and tool integration.

```mermaid
graph TD
    SP["ServerProvider"] --> DRV["ProviderDriver"]
    DRV --> Claude["ClaudeAdapterV2"]
    DRV --> Codex["CodexAdapterV2"]
    DRV --> Pi["PiAdapterV2"]
    DRV --> OpenCode["OpenCodeAdapterV2"]
    DRV --> Cursor["CursorAdapterV2"]

    subgraph "Driver Runtimes"
        Claude --> claudeRun["ClaudeAgentSdkQuery"]
        Codex --> codexRun["effect-codex-app-server"]
        Pi --> piRun["makePiRpcConnection"]
        OpenCode --> openCodeRun["OpenCode2Client"]
        Cursor --> cursorRun["CursorAgentSdk"]
    end

    style SP fill:none,stroke:#333,stroke-width:2px
    style DRV fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Provider Driver Architecture and Code Entities**

Sources:
- [packages/provider-pi/src/server/adapter.ts:60-76]()
- [packages/provider-opencode/src/server/v2/adapter.ts:64-67]()
- [packages/provider-cursor/src/server/adapter.ts:75-77]()

---

## Claude Driver

The Claude driver integrates with Anthropic's Claude models via the official SDK package `@anthropic-ai/claude-agent-sdk`.

### Session Runtime and Maintenance

- Implemented via `ClaudeAdapterV2` and associated support files, managing conversational state, checkpoints, and token tracking.
- Uses a package-managed maintenance resolver configured to interact with the underlying SDK executable path and version requirements.
- Discovers project skills and plans skill dispatches, injecting runtime instructions and tool rules.

Sources:
- [apps/server/src/orchestration-v2/Adapters/ClaudeAdapterV2.ts:25-48]()

---

## Codex Driver

The Codex driver integrates primarily with OpenAI models through the `effect-codex-app-server` package and custom App Server protocols.

### Session Runtime and Managed Mode

- Supports managed setup modes which dispatch to managed provider factories and initialize parameters via `buildCodexInitializeParams`.
- Relies on Effect services including secret stores and process spawners from `effect/process`.
- Employs shadow home materialization and maintenance resolvers targeting `@openai/codex`.

Sources:
- [packages/provider-core/src/server/maintenanceResolver.ts:66-99]()
- [apps/server/src/provider/providerMaintenanceRunner.test.ts:45-76]()

---

## Cursor Driver

The Cursor driver interfaces with the Cursor Agent SDK (`@cursor/sdk`), supporting deep repository indexing, workspace MCP server injection, and task execution.

### Capabilities and State Handling

- Defined by `CursorProviderCapabilitiesV2` specifying robust support for planning, subagents, and model switching [packages/provider-cursor/src/server/adapter.ts:82-178]().
- Implements custom skill discovery via `discoverCursorSkills` and command rewriting via `rewriteCursorSkillMentions` [packages/provider-cursor/src/server/adapter.ts:52-58]().
- Manages sandbox agent policies through `cursorRuntimeAgentPolicy` [packages/provider-cursor/src/server/adapter.ts:180-192]().

Sources:
- [packages/provider-cursor/src/server/adapter.ts:1-192]()
- [packages/provider-cursor/src/server/adapter.test.ts:75-103]()

---

## Grok, OpenCode, Muse, Pi, Kiro, and Antigravity Drivers

These drivers connect to alternative agent runtimes, CLI wrappers, and protocol adapters:

- **Grok Driver**: Integrates XAI/Grok capabilities through protocol adapters and prompt completion runtimes.
- **OpenCode Driver**: Implemented via `@opencode-ai/sdk/v2` and `OpenCode2AdapterV2`, communicating over Server-Sent Events (SSE) and JSON-RPC endpoints [packages/provider-opencode/src/server/v2/adapter.ts:1-67](). Manages session instructions via `session.instructions.entry.put` and workspace MCP servers [packages/provider-opencode/src/server/adapter.ts:1-89]().
- **Muse Driver**: Connects to Muse-compatible server runtimes following the structured driver layout in model manifests.
- **Pi Driver**: Implemented via `@t3tools/provider-pi`, communicating over JSON-RPC via `makePiRpcConnection` and `makePiAdapterV2` [packages/provider-pi/src/server/adapter.ts:60-76](). Features strict process isolation, RPC request timeouts, and subagent stream parsing [packages/provider-pi/src/server/adapter.ts:90-104]().
- **Kiro Driver**: Connects to Kiro agent runtimes with specialized capability probes for file modifications and command execution.
- **Antigravity Driver**: Manages interaction with the Antigravity AI agent runtime, handling instance directories under the host state directory and cleaning up orphan runtime temporary files on startup.

Sources:
- [packages/provider-pi/src/server/adapter.ts:60-104]()
- [packages/provider-opencode/src/server/v2/adapter.ts:1-67]()
- [packages/provider-opencode/src/server/adapter.ts:1-89]()

---

## Model Manifest and Catalog Integration

T3Code providers share a structured model catalog and version manifest mechanism that specifies version compatibility ranges, recommended versions, and model limits for each driver kind.

```mermaid
graph TD
    Manifest["ModelManifest"] --> Comp["CompatibilityRules"]
    Manifest --> Current["CurrentModelsLookup"]
    Manifest --> Prov["ProviderProfilesAndModels"]
    Comp --> Driver["DriverVersionStatus"]

    style Manifest fill:none,stroke:#333,stroke-width:2px
    style Comp fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Model Manifest Structure**

Sources:
- [packages/provider-core/src/server/maintenanceResolver.ts:1-38]()
- [apps/server/src/provider/providerMaintenanceRunner.test.ts:35-42]()

---

## Usage Limits, Maintenance, and Version Resolution

Subscription usage limits, window calculations, rate tracking, and package maintenance are centralized in shared utility modules (`maintenanceResolver.ts`) and provider runner services [packages/provider-core/src/server/maintenanceResolver.ts:66-164]().

```mermaid
graph TD
    MaintenanceCap["makeProviderMaintenanceCapabilities"] --> Resolver["PackageManagedProviderMaintenanceResolver"]
    Resolver --> Check["CheckCommandPathAndMise"]
    Check --> UpdateAction["makeTargetedProviderUpdateAction"]

    style MaintenanceCap fill:none,stroke:#333,stroke-width:2px
    style Resolver fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Maintenance and Version Resolution Data Flow**

Sources:
- [packages/provider-core/src/server/maintenanceResolver.ts:129-164]()
- [apps/server/src/provider/providerMaintenanceRunner.test.ts:35-76]()

---

# Provider Drivers Bridging Natural Language to Code Entities

```mermaid
flowchart TD
    NL_OpenCode["OpenCode AI Provider"] --> |"implemented by"| OpenCodeDriver["OpenCode2AdapterV2 (packages/provider-opencode/src/server/v2/adapter.ts)"]
    OpenCodeDriver --> |"dispatches client"| OpenCodeClient["OpenCode2Client"]

    NL_Pi["Pi AI Provider"] --> |"implemented by"| PiDriver["PiAdapterV2 (packages/provider-pi/src/server/adapter.ts)"]
    PiDriver --> |"establishes rpc"| PiRpc["makePiRpcConnection"]

    NL_Cursor["Cursor AI Provider"] --> |"implemented by"| CursorDriver["CursorAdapterV2 (packages/provider-cursor/src/server/adapter.ts)"]
    CursorDriver --> |"queries sdk"| CursorSdk["CursorAgentSdkRunner"]

    style NL_OpenCode fill:none,stroke:#333,stroke-width:2px
    style NL_Pi fill:none,stroke:#333,stroke-width:2px
    style NL_Cursor fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Natural Language Space to Code Entity Space (Driver Implementations)**

Sources:
- [packages/provider-opencode/src/server/v2/adapter.ts:64-67]()
- [packages/provider-pi/src/server/adapter.ts:60-76]()
- [packages/provider-cursor/src/server/adapter.ts:75-77]()

---

```mermaid
flowchart TD
    NL_Maintenance["Provider Maintenance & Updates"] --> |"resolves capabilities"| MaintenanceResolver["makePackageManagedProviderMaintenanceResolver (packages/provider-core/src/server/maintenanceResolver.ts)"]
    MaintenanceResolver --> |"runs update action"| MaintenanceRunner["providerMaintenanceRunner.ts (apps/server/src/provider/providerMaintenanceRunner.ts)"]
    MaintenanceRunner --> |"updates instance state"| ProviderRegistry["ProviderRegistry"]

    style NL_Maintenance fill:none,stroke:#333,stroke-width:2px
    style MaintenanceResolver fill:none,stroke:#333,stroke-width:2px
    style MaintenanceRunner fill:none,stroke:#333,stroke-width:2px
```

**Diagram: Natural Language Space to Code Entity Space (Maintenance & Version Resolution)**

Sources:
- [packages/provider-core/src/server/maintenanceResolver.ts:30-38]()
- [apps/server/src/provider/providerMaintenanceRunner.test.ts:36-42]()

---

