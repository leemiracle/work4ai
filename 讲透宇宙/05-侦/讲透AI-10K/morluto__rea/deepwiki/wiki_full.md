# Page: REA Overview

# REA Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/reverse-engineer-anything/SKILL.md](.agents/skills/reverse-engineer-anything/SKILL.md)
- [.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md](.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md)
- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/index.md](docs/index.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/lib/catalog-builders.mjs](scripts/lib/catalog-builders.mjs)
- [scripts/lib/catalog-core.mjs](scripts/lib/catalog-core.mjs)
- [server.json](server.json)
- [src/application/CapabilityInventory.test.ts](src/application/CapabilityInventory.test.ts)
- [src/application/CapabilityInventory.ts](src/application/CapabilityInventory.ts)
- [src/application/binary/BinarySessionPort.ts](src/application/binary/BinarySessionPort.ts)
- [src/catalogIdentity.ts](src/catalogIdentity.ts)
- [src/cliCommandNames.ts](src/cliCommandNames.ts)
- [src/contracts/toolContracts.ts](src/contracts/toolContracts.ts)
- [src/contracts/toolEffects.test.ts](src/contracts/toolEffects.test.ts)
- [src/contracts/toolEffects.ts](src/contracts/toolEffects.ts)
- [src/generatedPackageMetadata.ts](src/generatedPackageMetadata.ts)
- [src/server/createServer.ts](src/server/createServer.ts)
- [src/server/mcpClientMetadata.ts](src/server/mcpClientMetadata.ts)
- [src/server/registerSessionStatusTool.ts](src/server/registerSessionStatusTool.ts)
- [src/server/registerSessionTools.ts](src/server/registerSessionTools.ts)
- [src/server/sessionAvailabilityPolicy.ts](src/server/sessionAvailabilityPolicy.ts)
- [tests/boundary/mcp/clientCapabilities.test.ts](tests/boundary/mcp/clientCapabilities.test.ts)
- [tests/boundary/mcp/serverIdentity.test.ts](tests/boundary/mcp/serverIdentity.test.ts)
- [tests/boundary/mcp/sessionMcp.test.ts](tests/boundary/mcp/sessionMcp.test.ts)

</details>



REA (Reverse Engineer Anything) is a local-only CLI and Model Context Protocol (MCP) server engineered to provide coding agents and developers with deep reverse-engineering capabilities. It supports analyzing native binaries, managed assemblies (.NET), JavaScript and Electron applications, browsers, Android packages, and firmware, translating low-level operations into structured, verifiable evidence [package.json:1-32](), [README.md:8-64]().

## Purpose and Scope

REA bridges the gap between high-level agentic workflows and low-level binary analysis. By running entirely locally, it protects proprietary or sensitive targets while exposing a unified JSON-RPC MCP interface and terminal command surface [package.json:41-44](), [README.md:52-70]().

Sources: [package.json:1-44](), [README.md:8-70]()

## Architecture at a Glance

REA is structured as a layered ESM TypeScript application where dependencies flow inward. Domain semantics and contracts reside at the core, bounded by provider adapters, shared application workflows, and outer CLI/MCP server adapters.

**Diagram: Natural Language to Code Entity Architecture Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Agent["CodingAgentInstruction"]
    end

    subgraph "REA Code Entity Space"
        CLI["scripts/rea.mjs"]
        Server["src/main.ts"]
        ServerFactory["src/server/createServer.ts"]
        CapabilityInv["src/application/CapabilityInventory.ts"]
    end

    Agent --> CLI
    CLI --> Server
    Server --> ServerFactory
    ServerFactory --> CapabilityInv
```
Sources: [package.json:41-44](), [src/application/CapabilityInventory.ts:1-124]()

**Diagram: Layered Architecture Flow**
```mermaid
graph TD
    Adapter["CLI/MCP Adapters (src/cli.ts, src/main.ts)"] --> App["Application Layer (src/application/)"]
    App --> Contracts["Contracts Layer (src/contracts/)"]
    Contracts --> Domain["Domain Layer (src/domain/)"]
    Domain --> Providers["Providers Layer (src/providers/)"]
```
Sources: [package.json:1-44](), [src/application/CapabilityInventory.ts:1-124]()

## Tool Families and Capabilities

REA exposes an extensive catalog of tools organized across specific analysis families, ranging from direct proxy primitives to complex workflows, session management, and artifact readers [package.json:15-32]().

**Diagram: Natural Language to Code Entity Tool Space Bridge**
```mermaid
graph TD
    subgraph "Natural Language Space"
        Task["PromptAnalyzeFunction"]
    end

    subgraph "REA Code Entity Space"
        ToolContracts["src/contracts/toolContracts.ts"]
        ToolEffects["src/contracts/toolEffects.ts"]
        CreateServer["src/server/createServer.ts"]
    end

    Task --> ToolContracts
    ToolContracts --> ToolEffects
    ToolEffects --> CreateServer
```
Sources: [src/contracts/toolContracts.ts:1-1]() [src/contracts/toolEffects.ts:1-45](), [src/server/createServer.ts:1-105]()

## Child Pages Navigation

For detailed technical references and implementation internals, refer to the child pages:

- **Getting Started**: Install via `npx` or `npm`, run `rea setup`, `rea doctor`, `rea update`, `rea uninstall`, connect coding agents (Claude Code, Codex, Cursor, Gemini, VS Code), and install optional providers. For details, see [Getting Started](#1.1).
- **Configuration Reference**: Environment variables, `AppConfig` and `parseConfig` parsing logic, client configuration documents and dialects, identity and product catalog digests, cache and state paths, and logging levels. For details, see [Configuration Reference](#1.2).
- **Setup, Doctor and Uninstall Internals**: How `runSetup`'s plan/apply state machine operates, `SetupHost`, `SetupSkill`, `Doctor` diagnostics, client registration status, update maintenance, and uninstall work internally. For details, see [Setup, Doctor and Uninstall Internals](#1.3).

Sources: [package.json:1-48](), [src/application/CapabilityInventory.ts:1-124]()

---

# Page: Getting Started

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.release-please-manifest.json](.release-please-manifest.json)
- [CHANGELOG.md](CHANGELOG.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [scripts/verify-package-environment.d.mts](scripts/verify-package-environment.d.mts)
- [scripts/verify-package-environment.mjs](scripts/verify-package-environment.mjs)
- [server.json](server.json)
- [src/application/ClientConfigurationDocument.ts](src/application/ClientConfigurationDocument.ts)
- [src/application/ClientRegistrationStatus.ts](src/application/ClientRegistrationStatus.ts)
- [src/application/Doctor.test.ts](src/application/Doctor.test.ts)
- [src/application/Doctor.ts](src/application/Doctor.ts)
- [src/application/DoctorDiagnostics.ts](src/application/DoctorDiagnostics.ts)
- [src/application/HopperDownload.test.ts](src/application/HopperDownload.test.ts)
- [src/application/HopperDownload.ts](src/application/HopperDownload.ts)
- [src/application/HopperReleaseFeed.test.ts](src/application/HopperReleaseFeed.test.ts)
- [src/application/HopperReleaseFeed.ts](src/application/HopperReleaseFeed.ts)
- [src/application/LinuxHopper.test.ts](src/application/LinuxHopper.test.ts)
- [src/application/LinuxHopper.ts](src/application/LinuxHopper.ts)
- [src/application/LinuxHopperPackageRuntime.test.ts](src/application/LinuxHopperPackageRuntime.test.ts)
- [src/application/LinuxHopperPublisher.test.ts](src/application/LinuxHopperPublisher.test.ts)
- [src/application/LinuxHopperPublisher.ts](src/application/LinuxHopperPublisher.ts)
- [src/application/MacHopper.test.ts](src/application/MacHopper.test.ts)
- [src/application/MacHopper.ts](src/application/MacHopper.ts)
- [src/application/Setup.configuration.test.ts](src/application/Setup.configuration.test.ts)
- [src/application/Setup.fixture.ts](src/application/Setup.fixture.ts)
- [src/application/Setup.planning.test.ts](src/application/Setup.planning.test.ts)
- [src/application/Setup.recovery.test.ts](src/application/Setup.recovery.test.ts)
- [src/application/Setup.ts](src/application/Setup.ts)
- [src/application/SetupClientConfiguration.ts](src/application/SetupClientConfiguration.ts)
- [src/application/SetupClients.ts](src/application/SetupClients.ts)
- [src/application/SetupHost.ts](src/application/SetupHost.ts)
- [src/application/SetupInstallFailure.test.ts](src/application/SetupInstallFailure.test.ts)
- [src/application/SetupInstallFailure.ts](src/application/SetupInstallFailure.ts)
- [src/application/SetupPlan.ts](src/application/SetupPlan.ts)
- [src/application/SetupSkill.ts](src/application/SetupSkill.ts)
- [src/application/SetupTypes.ts](src/application/SetupTypes.ts)
- [src/application/SupportedClients.ts](src/application/SupportedClients.ts)
- [src/application/Uninstall.ts](src/application/Uninstall.ts)
- [src/generatedPackageMetadata.ts](src/generatedPackageMetadata.ts)
- [tests/acceptance/setup/automaticClientSetup.test.ts](tests/acceptance/setup/automaticClientSetup.test.ts)
- [tests/acceptance/setup/repeatedClientSetup.test.ts](tests/acceptance/setup/repeatedClientSetup.test.ts)
- [tests/boundary/filesystem/clientLifecycle.test.ts](tests/boundary/filesystem/clientLifecycle.test.ts)
- [tests/boundary/filesystem/clientRegistrationStatus.test.ts](tests/boundary/filesystem/clientRegistrationStatus.test.ts)
- [tests/boundary/filesystem/ompClientConfiguration.test.ts](tests/boundary/filesystem/ompClientConfiguration.test.ts)
- [tests/boundary/filesystem/setupSkill.test.ts](tests/boundary/filesystem/setupSkill.test.ts)
- [tests/boundary/setup/linuxHopperPublisherVerification.test.ts](tests/boundary/setup/linuxHopperPublisherVerification.test.ts)
- [tests/boundary/setup/macosHopperPublisherVerification.test.ts](tests/boundary/setup/macosHopperPublisherVerification.test.ts)
- [tests/fixtures/clientEnvironment.ts](tests/fixtures/clientEnvironment.ts)
- [tests/process-global/hopperDownloadDeadline.test.ts](tests/process-global/hopperDownloadDeadline.test.ts)
- [tests/process-global/hopperDownloadHttpFailure.test.ts](tests/process-global/hopperDownloadHttpFailure.test.ts)
- [tests/process-global/hopperDownloadRedirect.test.ts](tests/process-global/hopperDownloadRedirect.test.ts)

</details>



## Purpose and Scope
This page provides a technical guide for installing, configuring, and maintaining REA (Reverse Engineer Anything). It covers the idempotent setup workflow (`runSetup`), environment diagnostics (`collectDoctorDiagnostics`), transactional client configuration for Model Context Protocol (MCP) coding agents via `configureClientConfiguration` [src/application/SetupClientConfiguration.ts:94-127](), optional analysis providers, and maintenance workflows including `runUninstall` and package updates.

Sources: [src/application/SetupClientConfiguration.ts:94-127](), [src/application/Setup.ts:93-139]()

## Prerequisites and System Requirements

REA operates locally across native binaries, managed assemblies, JavaScript/Electron applications, and web runtimes. Execution requires a compatible Node.js environment and optional native analysis engines depending on target scopes.

| Requirement | Minimum Version / Spec | Verification Command |
| :--- | :--- | :--- |
| **Operating System** | macOS 12+, Ubuntu 24.04+, Fedora 41+, 64-bit Arch Linux, CachyOS, or Windows x64 | `uname -a` or `sw_vers -productVersion` |
| **Node.js** | ^22.23.4 || ^24.22.1 || >=26.12.1 | `node --version` |
| **Hopper Disassembler** | v4 or v5 (macOS/Linux) | `rea doctor` |
| **Ghidra** | 12.1.x (Windows/Linux/macOS) | `rea doctor` |
| **JDK** | 17+ (for JADX), 21+ (for Ghidra 12.1.x) | `java -version` |

Sources: [package.json:45-47](), [src/application/Doctor.ts:122-126]()

## Installation and Setup (`rea setup`)

The primary entry point for agent and CLI configuration is the `setup` command executed via `runSetup` [src/application/Setup.ts:93-139]() and orchestrated by `systemSetupHost`.

### Automated Setup via npx
To configure agents and verify the local environment, execute:
```bash
npx rea-agents setup
```
Setup previews configuration changes, establishes backup snapshots, and requests explicit user approval before modifying client configuration files or registering MCP servers.

### Setup State Machine and Execution Flow

Title: "Setup State Machine and Execution Flow"
```mermaid
graph TD
    Start["runSetup"] --> Discover["discoverSetupState"];
    Discover --> Plan["planSetupActions"];
    Plan --> Interactive{"Interactive Option?"};
    Interactive -- Yes --> Confirm["ConfirmInteractiveSetup"];
    Interactive -- No --> Apply["ApplySetupActions"];
    Confirm --> Apply;
    Apply --> HopperInstall["InstallHopperIfApproved"];
    HopperInstall --> ClientConfig["configureClientConfiguration"];
    ClientConfig --> SkillInstall["installCanonicalSkill"];
    SkillInstall --> Complete["ReturnSetupResult"];

    subgraph "Setup Host"
        SetupHost["systemSetupHost"]
    end

    Discover -.-> SetupHost
    ClientConfig -.-> SetupHost
```
Sources: [src/application/Setup.ts:93-139](), [src/application/SetupHost.ts:28-30]()

## Connecting Coding Agents and Optional Providers

REA supports automated or manual registration with popular coding agents and developer environments:
- **Claude Code** (`.claude-plugin/plugin.json`, global settings)
- **Codex** (`.codex-plugin/plugin.json`, `mcp.json`)
- **Cursor** (`.cursor-plugin/plugin.json`, `mcp.json`)
- **Gemini CLI** (`gemini` configuration files)
- **VS Code** (MCP extension integration)

### Installing Optional Providers
Optional native analysis providers (such as Ghidra, Hopper, IDA, or JADX) can be installed alongside REA or configured via environment variables. `rea doctor` inspects these provider paths to ensure proper bootstrapping.

Sources: [package.json:110-116](), [src/application/Doctor.ts:121-160]()

## Client Configuration and Transaction Lifecycle

REA integrates with coding agents by updating their local configuration documents using `configureClientConfiguration` [src/application/SetupClientConfiguration.ts:94-127]().

### Transactional File Updates
To prevent configuration corruption, updates enforce a strict transaction sequence:
1. **Document Parsing**: Parses files using `parseClientConfiguration` [src/application/ClientConfigurationDocument.ts:175-190]().
2. **Recovery Backup**: Preserves current bytes using `preserveCurrentRecoveryBackup` [src/application/SetupRecoveryBackup.ts:48-50]() before making edits.
3. **Atomic Publication**: Writes updates via `ClientConfigurationPublication.write` [src/application/Uninstall.ts:118-119]().
4. **Readback Validation**: Verifies successful parsing and rolls back automatically if readback fails [src/application/SetupClientConfiguration.ts:114-127]().

### Natural Language Space to Code Entity Space: Client Configuration

Title: "Client Configuration Transaction Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserAction["ConfigureREAServerForCodexAndCursor"]
    end

    subgraph "CodeEntitySpace"
        ConfigClient["configureClientConfiguration"]
        ParseDoc["parseClientConfiguration"]
        DocStruct["ClientConfigurationDocument"]
        WritePub["ClientConfigurationPublication"]
        BackupProto["preserveCurrentRecoveryBackup"]
    end

    subgraph "SystemFileSpace"
        CodexToml[".codex/config.toml"]
        CursorJson[".cursor/mcp.json"]
        BackupFile[".rea.backup"]
    end

    UserAction --> ConfigClient
    ConfigClient --> ParseDoc
    ParseDoc --> DocStruct
    ConfigClient --> BackupProto
    ConfigClient --> WritePub
    WritePub --> CodexToml
    WritePub --> CursorJson
    BackupProto -.-> BackupFile
```
Sources: [src/application/SetupClientConfiguration.ts:94-127](), [src/application/ClientConfigurationDocument.ts:175-190](), [src/application/SetupRecoveryBackup.ts]()

## Verifying the Environment (`rea doctor`)

The `doctor` command executes read-only diagnostic checks across system runtimes, path variables, analysis provider configurations, and MCP client registration states via `readClientRegistrationStatuses` [src/application/ClientRegistrationStatus.ts:135-142]().

```bash
rea doctor
```

### Natural Language Space to Code Entity Space: Diagnostics

Title: "Doctor Diagnostics Data Flow"
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        UserReq["CheckWhyGhidraOrHopperIsFailing"]
    end

    subgraph "CodeEntitySpace"
        DoctorMod["readClientRegistrationInspections"]
        DoctorHostInterface["DoctorHost"]
    end

    subgraph "SystemFileSpace"
        BinHopper["HopperExecutable"]
        GhidraDir["GHIDRA_INSTALL_DIR"]
        JavaHome["JAVA_HOME"]
    end

    UserReq --> DoctorMod
    DoctorMod --> DoctorHostInterface
    DoctorHostInterface --> BinHopper
    DoctorHostInterface --> GhidraDir
    DoctorHostInterface --> JavaHome
```
Sources: [src/application/ClientRegistrationStatus.ts:135-151](), [src/application/Doctor.ts:121-160]()

## Maintenance: Update and Uninstall

### Updating REA (`rea update`)
To update a global installation of REA, execute:
```bash
rea update
```
This command checks published package registries, updates dependencies, and refreshes existing client MCP registrations.

### Uninstalling REA (`rea uninstall`)
To remove REA-owned agent configurations and managed skill files without disturbing external analysis tools like Hopper or Ghidra:
```bash
rea uninstall
```
To purge local caches and evidence state alongside registrations:
```bash
rea uninstall --purge-data
```
Uninstallation is implemented using the `UninstallHost` and `UninstallFileSystem` abstractions to guarantee idempotency and transactional safety [src/application/Uninstall.ts:89-124]().

Sources: [src/application/Uninstall.ts:89-164]()

---

# Page: Configuration Reference

# Configuration Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/.vitepress/documentation.ts](docs/.vitepress/documentation.ts)
- [docs/README.md](docs/README.md)
- [docs/design/rea-limit-inventory.md](docs/design/rea-limit-inventory.md)
- [scripts/verify/architecture-guards.mjs](scripts/verify/architecture-guards.mjs)
- [scripts/verify/rea-numeric-limits.d.mts](scripts/verify/rea-numeric-limits.d.mts)
- [scripts/verify/rea-numeric-limits.mjs](scripts/verify/rea-numeric-limits.mjs)
- [src/application/ClientConfigurationFiles.ts](src/application/ClientConfigurationFiles.ts)
- [src/application/ClientRegistrationEnvironment.ts](src/application/ClientRegistrationEnvironment.ts)
- [src/application/DshCordisPatch.ts](src/application/DshCordisPatch.ts)
- [src/application/DshCordisYaml.ts](src/application/DshCordisYaml.ts)
- [src/application/HermesClientHome.ts](src/application/HermesClientHome.ts)
- [src/application/HermesConfigurationYaml.test.ts](src/application/HermesConfigurationYaml.test.ts)
- [src/application/HermesConfigurationYaml.ts](src/application/HermesConfigurationYaml.ts)
- [src/application/SetupRegistrationEnvironment.ts](src/application/SetupRegistrationEnvironment.ts)
- [src/application/YamlSequenceAnnotations.ts](src/application/YamlSequenceAnnotations.ts)
- [src/config.test.ts](src/config.test.ts)
- [src/config/analysisSettings.ts](src/config/analysisSettings.ts)
- [src/config/bridgeMaxRequestBytes.test.ts](src/config/bridgeMaxRequestBytes.test.ts)
- [src/config/bridgeMaxRequestBytes.ts](src/config/bridgeMaxRequestBytes.ts)
- [src/config/captureDecoderHeap.test.ts](src/config/captureDecoderHeap.test.ts)
- [src/config/captureDecoderHeap.ts](src/config/captureDecoderHeap.ts)
- [src/config/environment.ts](src/config/environment.ts)
- [src/config/parseConfig.ts](src/config/parseConfig.ts)
- [src/config/regexMatchingDeadline.test.ts](src/config/regexMatchingDeadline.test.ts)
- [src/config/regexMatchingDeadline.ts](src/config/regexMatchingDeadline.ts)
- [src/config/regexWorkerHeapRequest.test.ts](src/config/regexWorkerHeapRequest.test.ts)
- [src/config/regexWorkerHeapRequest.ts](src/config/regexWorkerHeapRequest.ts)
- [src/config/types.ts](src/config/types.ts)
- [src/domain/analysisOperationSnapshot.ts](src/domain/analysisOperationSnapshot.ts)
- [src/domain/numericLimitRegistry.test.ts](src/domain/numericLimitRegistry.test.ts)
- [src/domain/numericLimitRegistry.ts](src/domain/numericLimitRegistry.ts)
- [src/setupEnvironment.test.ts](src/setupEnvironment.test.ts)
- [tests/acceptance/setup/dshClientSetup.test.ts](tests/acceptance/setup/dshClientSetup.test.ts)
- [tests/acceptance/setup/hermesAliasedTableSetup.test.ts](tests/acceptance/setup/hermesAliasedTableSetup.test.ts)
- [tests/acceptance/setup/hermesClientSetup.test.ts](tests/acceptance/setup/hermesClientSetup.test.ts)
- [tests/acceptance/setup/registrationRuntimeEnvironmentCli.test.ts](tests/acceptance/setup/registrationRuntimeEnvironmentCli.test.ts)
- [tests/boundary/filesystem/asarHeaderAdmission.test.ts](tests/boundary/filesystem/asarHeaderAdmission.test.ts)
- [tests/boundary/filesystem/clientConfigurationEnvironment.test.ts](tests/boundary/filesystem/clientConfigurationEnvironment.test.ts)
- [tests/boundary/filesystem/clientConfigurationLayeredEnvironment.test.ts](tests/boundary/filesystem/clientConfigurationLayeredEnvironment.test.ts)
- [tests/boundary/filesystem/dshClientConfiguration.test.ts](tests/boundary/filesystem/dshClientConfiguration.test.ts)
- [tests/boundary/filesystem/hermesClientConfiguration.test.ts](tests/boundary/filesystem/hermesClientConfiguration.test.ts)
- [tests/boundary/filesystem/kimiClientConfiguration.test.ts](tests/boundary/filesystem/kimiClientConfiguration.test.ts)
- [tests/boundary/filesystem/zcodeClientConfiguration.test.ts](tests/boundary/filesystem/zcodeClientConfiguration.test.ts)
- [tests/boundary/mcp/artifactInspectionCoverageMcp.test.ts](tests/boundary/mcp/artifactInspectionCoverageMcp.test.ts)
- [tests/boundary/process/numericLimitGuardPermission.test.ts](tests/boundary/process/numericLimitGuardPermission.test.ts)
- [tests/evaluation/numericLimitCheck.test.ts](tests/evaluation/numericLimitCheck.test.ts)

</details>



The REA configuration system manages how the application interacts with analysis providers, validates target binaries and execution environments, handles logging, and integrates with client applications via Model Context Protocol (MCP) registrations. Configuration is primarily driven by environment variables parsed and validated into a type-safe `AppConfig` object at the application composition root. It also governs client configuration documents, registry dialects, identity and product catalog digests, cache and state paths, logging levels, and the numeric limit registry.

---

## Configuration Data Flow and Composition Root

The configuration lifecycle begins when process inputs and environment maps are ingested at the composition root [src/config/parseConfig.ts:115-165](). The raw environment is processed via `parseEnvironment` [src/config/environment.ts:176-179](), validated against schema definitions, and materialized into a structured `AppConfig` record before being supplied to downstream application services like session handlers and transport adapters.

### Diagram: Configuration Flow and Composition Root

"Configuration Flow: Environment to Runtime"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
  NL_Env["EnvironmentVariables"]
  end

  subgraph "CodeEntitySpace"
  parseConfig["parseConfig(src/config/parseConfig.ts)"]
  parseEnvironment["parseEnvironment(src/config/environment.ts)"]
  AppConfig["AppConfig(src/config/types.ts)"]
  run["run(src/main.ts)"]
  end

  NL_Env --> parseConfig
  parseConfig --> parseEnvironment
  parseEnvironment --> AppConfig
  AppConfig --> run
```

Sources: [src/config/parseConfig.ts:115-165](), [src/config/environment.ts:176-179](), [src/config/types.ts:1-25]()

---

## Environment Variables Reference

REA evaluates specific environment variables to control its execution profile, provider selections, and integration parameters. These are parsed and validated by schema declarations in `environmentSchema` [src/config/environment.ts:40-119]() and explicit setup mapping functions [src/application/SetupRegistrationEnvironment.ts:99-107]().

| Variable | Type | Default | Description |
| :--- | :--- | :--- | :--- |
| `REA_LOG_LEVEL` | Enum | `info` | Logging verbosity threshold (`trace`, `debug`, `info`, `warn`, `error`, `fatal`, `silent`). [src/config/environment.ts:117]() |
| `REA_ANALYSIS_PROVIDER` | String | `auto` | Preferred analysis engine selector (`auto`, `ghidra`, `hopper`, etc.). [src/config/environment.ts:42]() |
| `HOPPER_LAUNCHER_PATH` | String | Platform-specific | Path to Hopper Disassembler launcher or binary. [src/config/environment.ts:113]() |
| `GHIDRA_INSTALL_DIR` | String | `undefined` | Installation root directory for Ghidra headless analyzer (must be absolute). [src/config/environment.ts:72-76]() |
| `JAVA_HOME` | String | `undefined` | Java runtime path for Ghidra initialization (must be absolute). [src/config/environment.ts:77-81]() |
| `REA_GHIDRA_STARTUP_TIMEOUT_MS` | Number | `180000` | Initialization timeout threshold for Ghidra headless runs. [src/config/environment.ts:87-89]() |
| `REA_GHIDRA_LANGUAGE_ID` | String | `undefined` | Optional Ghidra language override identifier. [src/config/environment.ts:100]() |
| `REA_GHIDRA_COMPILER_SPEC_ID` | String | `undefined` | Optional Ghidra compiler specification ID. [src/config/environment.ts:101]() |
| `REA_ILSPY_CMD_PATH` | String | `undefined` | Executable path for ILSpy CLI managed analysis provider. [src/config/environment.ts:108-112]() |
| `REA_MCP_MAX_RESPONSE_BYTES` | Number | `undefined` | Maximum response byte limit for MCP payloads. [src/config/environment.ts:43]() |
| `REA_MCP_INPUT_SCHEMA_PROFILE` | String | `undefined` | Schema profile level (`compact`, `full`) for MCP tool advertisements. [src/config/environment.ts:49]() |
| `REA_MCP_TOOL_FAMILIES` | String | `undefined` | Enabled MCP tool family filters. [src/config/environment.ts:50]() |

Sources: [src/config/environment.ts:40-119](), [src/application/SetupRegistrationEnvironment.ts:99-107]()

---

## The AppConfig Interface and Parsing

The internal configuration state is encapsulated by the `AppConfig` type definition, ensuring type safety across boundaries.

```typescript
export interface AppConfig {
  readonly logLevel: LogLevel;
  readonly analysisProvider: AnalysisProviderSelection;
  readonly hopperPath: string | undefined;
  readonly ghidraPath: string | undefined;
  // ... additional provider paths and runtime policies
}
```

The parsing pipeline validates the input environment map, resolves default tool locations via `defaultHopperLauncherPath` [src/config/parseConfig.ts:37-51](), and maps individual environment keys to typed configuration properties [src/config/parseConfig.ts:115-165]().

### Diagram: Mapping Natural Language Configuration Concepts to Code Entities

"Mapping Config Concepts to Code Symbols"
```mermaid
graph LR
  subgraph "NaturalLanguageSpace"
  NL_LOG["LoggingVerbosityLevel"]
  NL_PROV["AnalysisProviderSelector"]
  NL_HOPP["HopperLauncherPath"]
  NL_GH["GhidraInstallDirectory"]
  end

  subgraph "CodeEntitySpace"
  CE_LOG["REA_LOG_LEVEL(src/config/environment.ts)"]
  CE_PROV["REA_ANALYSIS_PROVIDER(src/config/environment.ts)"]
  CE_HOPP["HOPPER_LAUNCHER_PATH(src/config/environment.ts)"]
  CE_GH["GHIDRA_INSTALL_DIR(src/config/environment.ts)"]
  end

  NL_LOG --- CE_LOG
  NL_PROV --- CE_PROV
  NL_HOPP --- CE_HOPP
  NL_GH --- CE_GH
```

Sources: [src/config/environment.ts:40-119](), [src/config/parseConfig.ts:37-51](), [src/config/types.ts:1-25]()

---

## Client Configuration Documents and Dialects

REA registers itself as an MCP server within various coding agents and client applications. Each client uses distinct configuration structures, formats (JSON, JSONC, TOML, YAML, DSH/Cordis patches), and server table paths, categorized as dialects via `ClientConfigurationDocument` [tests/boundary/filesystem/clientConfigurationEnvironment.test.ts:34-48]().

### Client Configuration Processing

The function `clientRegistrationEnvironmentDetails` extracts and normalizes recorded settings from client configuration records while preserving custom string overrides and unsupported properties [src/application/ClientRegistrationEnvironment.ts:120-180](). Client setup transactions manage atomic writes, backups, and error recoveries during environment configuration [tests/boundary/filesystem/clientConfigurationEnvironment.test.ts:70-126]().

### Diagram: Client Configuration Document Processing

"ClientConfigurationDocumentProcessing"
```mermaid
graph TD
  subgraph "NaturalLanguageSpace"
  NL_Raw["RawClientConfigText"]
  end

  subgraph "CodeEntitySpace"
  parseClientConfiguration["parseClientConfiguration(src/application/ClientConfigurationDocument.ts)"]
  clientRegistrationEnvironmentDetails["clientRegistrationEnvironmentDetails(src/application/ClientRegistrationEnvironment.ts)"]
  ClientConfigurationDocument["ClientConfigurationDocument(src/application/ClientConfigurationDocument.ts)"]
  end

  NL_Raw --> parseClientConfiguration
  parseClientConfiguration --> clientRegistrationEnvironmentDetails
  clientRegistrationEnvironmentDetails --> ClientConfigurationDocument
```

Sources: [src/application/ClientConfigurationEnvironment.ts:120-180](), [tests/boundary/filesystem/clientConfigurationEnvironment.test.ts:34-48]()

---

## Numeric Limit Registry and Analysis Settings

REA enforces strict controls on numeric environment limits (`REA_` prefix) through a static verification script (`scripts/verify/rea-numeric-limits.mjs`) and structured definitions [scripts/verify/rea-numeric-limits.mjs:6-16](). Limits are categorized by their update mode (`runtime`, `restart`, or `parameter`) [docs/design/rea-limit-inventory.md:24-27]() and must either be declared as dynamic analysis settings or have explicit registry exceptions with documented provenance.

*   **Runtime Settings**: Adjustable dynamically using `update_analysis_settings` without restarting the process [docs/design/rea-limit-inventory.md:59-65](). Examples include `asar.max_header_bytes` and `ghidra.value_flow_max_operations` [docs/design/rea-limit-inventory.md:69-71]().
*   **Restart-Only Limits**: Durable limits read once upon process startup (e.g., timeout thresholds, buffer ceilings).
*   **Required Runtime Limits**: Specific limits managed via migration tracks that must map to runtime settings [scripts/verify/rea-numeric-limits.mjs:42-46]().

Sources: [scripts/verify/rea-numeric-limits.mjs:6-46](), [docs/design/rea-limit-inventory.md:24-71]()

---

## Digests, Cache, State Paths, and Logging Levels

REA relies on deterministic path resolution and cryptographic digests for configuration integrity:
*   **Cache and State Paths**: Temporary storage and caching directories default to local user paths (`~/.rea/cache` and `~/.rea/state`), governed by environment definitions and managed by setup and uninstall hosts.
*   **Logging Levels**: Managed via Pino based on `REA_LOG_LEVEL`, writing output strictly to `stderr` during MCP operations to protect `stdout` JSON-RPC streams [src/config/environment.ts:117]().
*   **Identity & Catalog Digests**: SHA-256 verification strings ensure immutable product catalog and capability matching during composition.

Sources: [src/config/environment.ts:117]()

---

# Page: Setup, Doctor and Uninstall Internals

# Setup, Doctor and Uninstall Internals

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/lib/mcp-startup-probe.d.mts](scripts/lib/mcp-startup-probe.d.mts)
- [scripts/lib/mcp-startup-probe.mjs](scripts/lib/mcp-startup-probe.mjs)
- [scripts/verify-package-environment.d.mts](scripts/verify-package-environment.d.mts)
- [scripts/verify-package-environment.mjs](scripts/verify-package-environment.mjs)
- [scripts/verify-package-mcp.mjs](scripts/verify-package-mcp.mjs)
- [scripts/verify-package-prompts.mjs](scripts/verify-package-prompts.mjs)
- [src/application/ClientConfigurationDocument.ts](src/application/ClientConfigurationDocument.ts)
- [src/application/ClientRegistrationStatus.ts](src/application/ClientRegistrationStatus.ts)
- [src/application/Doctor.test.ts](src/application/Doctor.test.ts)
- [src/application/Doctor.ts](src/application/Doctor.ts)
- [src/application/DoctorDiagnostics.ts](src/application/DoctorDiagnostics.ts)
- [src/application/Setup.configuration.test.ts](src/application/Setup.configuration.test.ts)
- [src/application/Setup.fixture.ts](src/application/Setup.fixture.ts)
- [src/application/Setup.planning.test.ts](src/application/Setup.planning.test.ts)
- [src/application/Setup.recovery.test.ts](src/application/Setup.recovery.test.ts)
- [src/application/Setup.ts](src/application/Setup.ts)
- [src/application/SetupClientConfiguration.ts](src/application/SetupClientConfiguration.ts)
- [src/application/SetupClients.ts](src/application/SetupClients.ts)
- [src/application/SetupHost.ts](src/application/SetupHost.ts)
- [src/application/SetupPlan.ts](src/application/SetupPlan.ts)
- [src/application/SetupSkill.ts](src/application/SetupSkill.ts)
- [src/application/SetupTypes.ts](src/application/SetupTypes.ts)
- [src/application/SupportedClients.ts](src/application/SupportedClients.ts)
- [src/application/Uninstall.ts](src/application/Uninstall.ts)
- [src/config/mcpStartupBudgets.test.ts](src/config/mcpStartupBudgets.test.ts)
- [src/config/mcpStartupBudgets.ts](src/config/mcpStartupBudgets.ts)
- [src/config/positiveDecimalInteger.ts](src/config/positiveDecimalInteger.ts)
- [src/mcpDoctor.ts](src/mcpDoctor.ts)
- [src/mcpStartupPolicy.ts](src/mcpStartupPolicy.ts)
- [src/server/promptCompletion.ts](src/server/promptCompletion.ts)
- [src/server/registerArtifactComparisonTool.test.ts](src/server/registerArtifactComparisonTool.test.ts)
- [src/server/registerArtifactComparisonTool.ts](src/server/registerArtifactComparisonTool.ts)
- [src/server/registerFunctionComparisonTool.ts](src/server/registerFunctionComparisonTool.ts)
- [src/server/registerInvestigationTools.ts](src/server/registerInvestigationTools.ts)
- [src/server/registerNativeFunctionMatchingTool.ts](src/server/registerNativeFunctionMatchingTool.ts)
- [tests/acceptance/applications/javascriptModuleResolutionSemantics.test.ts](tests/acceptance/applications/javascriptModuleResolutionSemantics.test.ts)
- [tests/acceptance/applications/javascriptNativeBindingOwnership.test.ts](tests/acceptance/applications/javascriptNativeBindingOwnership.test.ts)
- [tests/acceptance/setup/automaticClientSetup.test.ts](tests/acceptance/setup/automaticClientSetup.test.ts)
- [tests/acceptance/setup/repeatedClientSetup.test.ts](tests/acceptance/setup/repeatedClientSetup.test.ts)
- [tests/boundary/cli/mcpDoctorHelpCli.test.ts](tests/boundary/cli/mcpDoctorHelpCli.test.ts)
- [tests/boundary/filesystem/clientLifecycle.test.ts](tests/boundary/filesystem/clientLifecycle.test.ts)
- [tests/boundary/filesystem/clientRegistrationStatus.test.ts](tests/boundary/filesystem/clientRegistrationStatus.test.ts)
- [tests/boundary/filesystem/codebuddyClientConfiguration.test.ts](tests/boundary/filesystem/codebuddyClientConfiguration.test.ts)
- [tests/boundary/filesystem/javascript-applications/javascriptModuleSpecifierPaths.test.ts](tests/boundary/filesystem/javascript-applications/javascriptModuleSpecifierPaths.test.ts)
- [tests/boundary/filesystem/ompClientConfiguration.test.ts](tests/boundary/filesystem/ompClientConfiguration.test.ts)
- [tests/boundary/filesystem/setupSkill.test.ts](tests/boundary/filesystem/setupSkill.test.ts)
- [tests/boundary/mcp/mcpDoctor.test.ts](tests/boundary/mcp/mcpDoctor.test.ts)
- [tests/boundary/mcp/mcpStartupPolicy.test.ts](tests/boundary/mcp/mcpStartupPolicy.test.ts)
- [tests/boundary/mcp/promptCompletion.test.ts](tests/boundary/mcp/promptCompletion.test.ts)
- [tests/fixtures/clientEnvironment.ts](tests/fixtures/clientEnvironment.ts)
- [tests/fixtures/mcpStartupProbeChild.mjs](tests/fixtures/mcpStartupProbeChild.mjs)

</details>



This page details the internal workings of REA's setup, doctor, update maintenance, and uninstall processes. It covers the state machine used by `runSetup`, the roles of `SetupHost` and `SetupSkill`, how `Doctor` performs diagnostics and reports client registration status, update maintenance rules, and the mechanics of `Uninstall`. The goal is to provide a deep technical understanding of these core lifecycle operations.

## Setup Internals

The `runSetup` function orchestrates the setup process, which involves discovering the current state of the system, planning necessary actions, and then applying those actions [src/application/Setup.ts:93-193](). It operates as a state machine moving through discovery, planning, and application phases, with optional interactive confirmation steps.

### Setup State Machine (`runSetup`)

The `runSetup` function [src/application/Setup.ts:93-193]() is the entry point for setup. It accepts `SetupOptions`, a `SetupHost` instance [src/application/SetupHost.ts:127-189](), and an optional confirmation callback.

Setup begins by validating host compatibility via `hostRemediation` [src/application/SetupHost.ts:121-124](). If valid, initial state is retrieved via `initialSetupState()` [src/application/SetupHost.ts:188-191](), and `discoverSetupState` inspects detected clients and prerequisites [src/application/SetupPlan.ts:51-143](). Actions are preflighted with `planSetupActions` [src/application/SetupPlan.ts:146-180]() and applied transactionally.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["SetupRequest" --> B["DiscoverSystemState"]]
    end
    subgraph "CodeEntitySpace"
        C["runSetup()" src/application/Setup.ts:93] --> D["hostRemediation()" src/application/SetupHost.ts:121];
        D --> E["discoverSetupState()" src/application/SetupPlan.ts:51];
        E --> F["planSetupActions()" src/application/SetupPlan.ts:146];
        F --> G["configureClientConfiguration()" src/application/SetupClientConfiguration.ts:94];
    end
```
Sources: [src/application/Setup.ts:93-193](), [src/application/SetupHost.ts:121-189](), [src/application/SetupPlan.ts:51-180](), [src/application/SetupClientConfiguration.ts:94-128]()

### `SetupHost` and `SetupSkill`

`SetupHost` abstracts system-level dependencies for configuration and binary installations [src/application/SetupHost.ts:127-189](). `systemSetupHost` provides the production implementation [src/application/SetupHost.ts:127-189]().

Key components include:
* `SetupSkillInstallError`: Custom error class handling write, backup, and readback failures during skill publication [src/application/SetupSkill.ts:105-169]().
* `installCanonicalSkill`: Manages deployment of `SKILL.md` and reference guides into client destinations [src/application/SetupSkill.ts:36-38]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        H["SkillInstallation" --> I["VerifySkillDirectories"]]
    end
    subgraph "CodeEntitySpace"
        J["systemSetupHost()" src/application/SetupHost.ts:127] --> K["installCanonicalSkill()" src/application/SetupSkill.ts:36];
        K --> L["SetupSkillInstallError" src/application/SetupSkill.ts:105];
        J --> M["skillDestinations()" src/application/SetupHost.ts:181];
    end
```
Sources: [src/application/SetupHost.ts:127-189](), [src/application/SetupSkill.ts:36-38](), [src/application/SetupSkill.ts:105-169]()

## Doctor Diagnostics and Client Registration Status

The `doctor` command executes diagnostic checks across the system and gathers runtime details through `DoctorHost` [src/application/Doctor.ts:122-159]().

### `DoctorHost` and `DoctorReport`

`runDoctor` orchestrates probes across environment configurations, binary targets, tool paths, and client registrations, returning a structured `DoctorReport` [src/application/Doctor.ts:1-163](). Client registration status is evaluated by `readClientRegistrationStatuses` to verify whether agent configuration files are `aligned`, `stale`, `unknown`, `missing`, or `invalid` [src/application/ClientRegistrationStatus.ts:135-142]().

Sources: [src/application/Doctor.ts:1-163](), [src/application/ClientRegistrationStatus.ts:135-142]()

## Update Maintenance Internals

Update maintenance handles updating existing client registrations and skill files when a new version of REA is installed [src/application/ClientRegistrationStatus.ts:135-151]().

* `readClientRegistrationInspections` checks which installed agent integrations currently reference REA and require updates [src/application/ClientRegistrationStatus.ts:147-151]().
* User-disabled or natively foreign integrations are excluded from automatic maintenance updates to prevent overriding user intent [src/application/ClientRegistrationStatus.ts:1-57]().

Sources: [src/application/ClientRegistrationStatus.ts:1-151]()

## Uninstall Internals

The `uninstall` command removes REA-owned state from the system, including client registrations, the REA skill, and cached data [src/application/Uninstall.ts:155-164]().

### `runUninstall` and Purge Behavior

The `runUninstall` function relies on `UninstallHost` and `systemFileSystem` to inspect and remove client entries [src/application/Uninstall.ts:111-164](). Before modifying any configuration files, `inspectClient` checks that each file can be read and parsed safely [src/application/Uninstall.ts:155-158](). If a malformed configuration is encountered, uninstall terminates before making destructive changes. When run with purge options, local state and cache directories are removed after validation [src/application/Uninstall.ts:162]().

Sources: [src/application/Uninstall.ts:111-164]()

---

# Page: Architecture

# Architecture

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/reverse-engineer-anything/SKILL.md](.agents/skills/reverse-engineer-anything/SKILL.md)
- [.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md](.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md)
- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/pr-readiness.yml](.github/workflows/pr-readiness.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/index.md](docs/index.md)
- [release-please-config.json](release-please-config.json)
- [scripts/ci/npm-release.d.mts](scripts/ci/npm-release.d.mts)
- [scripts/ci/npm-release.mjs](scripts/ci/npm-release.mjs)
- [scripts/ci/pr-readiness.d.mts](scripts/ci/pr-readiness.d.mts)
- [scripts/ci/pr-readiness.mjs](scripts/ci/pr-readiness.mjs)
- [scripts/ci/release-recovery.mjs](scripts/ci/release-recovery.mjs)
- [scripts/ci/verified-package.mjs](scripts/ci/verified-package.mjs)
- [scripts/lib/catalog-builders.mjs](scripts/lib/catalog-builders.mjs)
- [scripts/lib/catalog-core.mjs](scripts/lib/catalog-core.mjs)
- [scripts/lib/docs-facts.mjs](scripts/lib/docs-facts.mjs)
- [scripts/lib/release-checkpoint.mjs](scripts/lib/release-checkpoint.mjs)
- [scripts/release-npm-tag.mjs](scripts/release-npm-tag.mjs)
- [scripts/verify-release-checkpoint.mjs](scripts/verify-release-checkpoint.mjs)
- [src/application/CapabilityInventory.test.ts](src/application/CapabilityInventory.test.ts)
- [src/application/CapabilityInventory.ts](src/application/CapabilityInventory.ts)
- [src/application/binary/BinarySessionPort.ts](src/application/binary/BinarySessionPort.ts)
- [src/catalogIdentity.ts](src/catalogIdentity.ts)
- [src/cliCommandNames.ts](src/cliCommandNames.ts)
- [src/contracts/toolContracts.ts](src/contracts/toolContracts.ts)
- [src/contracts/toolEffects.test.ts](src/contracts/toolEffects.test.ts)
- [src/contracts/toolEffects.ts](src/contracts/toolEffects.ts)
- [src/server/createServer.ts](src/server/createServer.ts)
- [src/server/mcpClientMetadata.ts](src/server/mcpClientMetadata.ts)
- [src/server/registerSessionStatusTool.ts](src/server/registerSessionStatusTool.ts)
- [src/server/registerSessionTools.ts](src/server/registerSessionTools.ts)
- [src/server/sessionAvailabilityPolicy.ts](src/server/sessionAvailabilityPolicy.ts)
- [tests/boundary/filesystem/ciVerifiedPackage.test.ts](tests/boundary/filesystem/ciVerifiedPackage.test.ts)
- [tests/boundary/filesystem/npmRelease.test.ts](tests/boundary/filesystem/npmRelease.test.ts)
- [tests/boundary/filesystem/prReadiness.test.ts](tests/boundary/filesystem/prReadiness.test.ts)
- [tests/boundary/filesystem/releaseCheckpoint.test.ts](tests/boundary/filesystem/releaseCheckpoint.test.ts)
- [tests/boundary/filesystem/releaseRecovery.test.ts](tests/boundary/filesystem/releaseRecovery.test.ts)
- [tests/boundary/filesystem/releaseWorkflow.test.ts](tests/boundary/filesystem/releaseWorkflow.test.ts)
- [tests/boundary/mcp/clientCapabilities.test.ts](tests/boundary/mcp/clientCapabilities.test.ts)
- [tests/boundary/mcp/serverIdentity.test.ts](tests/boundary/mcp/serverIdentity.test.ts)
- [tests/boundary/mcp/sessionMcp.test.ts](tests/boundary/mcp/sessionMcp.test.ts)
- [tests/conformance/releaseConfiguration.test.ts](tests/conformance/releaseConfiguration.test.ts)
- [tests/support/workflowGit.ts](tests/support/workflowGit.ts)

</details>



Purpose: Overview of the layered architecture (`src/domain/` → `src/contracts/` → providers → `src/application/` → `src/server/`, `src/cli.ts`), dependency rules from `AGENTS.md`, module boundary enforcement, and data flow. This is a parent page; detailed explanations reside in the linked child pages.

Sources: [AGENTS.md:17-18](), [src/server/createServer.ts:1-5](), [src/application/CapabilityInventory.ts:7-37](), [src/contracts/toolContracts.ts:47-95]()

## Layered Architecture Overview

The codebase is organized into a strict layered architecture where dependencies flow inward from adapters to core domain logic [AGENTS.md:17-18](). This hierarchy ensures separation of concerns, isolation of provider-specific binaries (such as Ghidra or Hopper), and testability of pure domain rules without process-global state dependencies.

Title: Layered Architecture and Code Entities
```mermaid
graph TD
    subgraph "Entry Points"
        DISPATCH["scripts/rea.mjs"]
        CLI["src/cli.ts"]
        MAIN["src/main.ts"]
    end

    subgraph "Adapters"
        SERVER["src/server/createServer.ts"]
    end

    subgraph "Application Layer"
        APP["src/application/"]
        CAP["src/application/CapabilityInventory.ts"]
    end

    subgraph "Contracts Layer"
        CONTRACTS["src/contracts/toolContracts.ts"]
    end

    subgraph "Domain Layer"
        DOMAIN["src/domain/"]
    end

    DISPATCH --> CLI
    DISPATCH --> MAIN
    MAIN --> SERVER
    MAIN --> APP
    CLI --> APP
    SERVER --> CONTRACTS
    SERVER --> APP
    CONTRACTS --> DOMAIN
    APP --> DOMAIN
```

Sources: [src/server/createServer.ts:1-5](), [src/application/CapabilityInventory.ts:7-37](), [src/contracts/toolContracts.ts:47-95]()

## Dependency Rules and Module Boundaries

REA enforces strict dependency boundaries across modules to prevent circular references and maintain clear layer separation [AGENTS.md:17-18](). Dependencies must flow inward: domain semantics and contracts, provider adapters, shared application workflows, then CLI/MCP adapters [AGENTS.md:17-18](). Engine protocols and provider-specific code are strictly kept out of domain and application layers [AGENTS.md:17-18](). Resolved import boundaries are continuously validated via module boundary checks integrated into lint and build scripts [CONTRIBUTING.md:24-26]().

Sources: [AGENTS.md:17-18](), [CONTRIBUTING.md:24-26](), [src/contracts/toolEffects.ts:1-23]()

## Data Flow

Data flows inward from entry points (`scripts/rea.mjs`, `src/main.ts`, `src/cli.ts`) into application orchestration services (`src/application/`), which coordinate binary sessions, artifact readers, and observation providers. The resulting data is shaped and validated against schemas defined in `src/contracts/` before being delivered to MCP clients via `createServer.ts` or written to stdout by CLI commands.

Title: End-to-End Data Flow and Component Mapping
```mermaid
graph LR
    INP["Client Input / CLI Args"] --> DISP["scripts/rea.mjs"]
    DISP --> MAIN["src/main.ts / src/cli.ts"]
    MAIN --> SERV["src/server/createServer.ts"]
    SERV --> APPS["src/application/"]
    APPS --> PROV["Providers / Artifact Readers"]
    APPS --> CONT["src/contracts/toolContracts.ts"]
    CONT --> OUT["MCP Response / JSON stdout"]
```

Sources: [src/server/createServer.ts:40-60](), [src/contracts/toolContracts.ts:47-95]()

---

## Architectural Sub-Topics

### 2.1 Entry Points and Dispatching
The script `scripts/rea.mjs` dispatches execution to `src/main.ts` for MCP stdio operation or `src/cli.ts` for one-shot command invocation, handling input parsing, error projections, and command registration.

For details, see [Entry Points and Dispatching](#2.1).

Sources: [src/cliCommandNames.ts:1-35]()

### 2.2 Domain Layer
Pure, provider-neutral business logic and data structures reside in `src/domain/`, including error algebras, evidence schemas, canonical digests, binary target resolution, and path normalization.

For details, see [Domain Layer](#2.2).

Sources: [src/application/CapabilityInventory.ts:1-50]()

### 2.3 Contracts and Tool Catalog
`src/contracts/` defines the comprehensive `ToolContract` inventory, input/output validation schemas, tool effects, capability migration rules, and generated catalogs such as `product-catalog.json`.

For details, see [Contracts and Tool Catalog](#2.3).

Sources: [src/contracts/toolContracts.ts:47-95](), [src/contracts/toolEffects.ts:1-23]()

### 2.4 Application Layer
`src/application/` manages binary sessions, `CapabilityInventory`, direct analysis passes, artifact graph construction, snapshot caches, and analysis views across multiple active providers.

For details, see [Application Layer](#2.4).

Sources: [src/application/CapabilityInventory.ts:7-37]()

### 2.5 Server Layer (MCP Adapter)
`src/server/createServer.ts` aggregates tool registration modules (official, enhanced, session, artifact, managed, electron, investigation, application) and maps tool execution results into MCP responses.

For details, see [Server Layer (MCP Adapter)](#2.5).

Sources: [src/server/createServer.ts:1-112]()

---

# Page: Entry Points and Dispatching

# Entry Points and Dispatching

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bundle-runtime.mjs](scripts/bundle-runtime.mjs)
- [scripts/prepack.mjs](scripts/prepack.mjs)
- [scripts/rea.mjs](scripts/rea.mjs)
- [scripts/verify/javascript/output.mjs](scripts/verify/javascript/output.mjs)
- [src/application/Utf8JsonInput.ts](src/application/Utf8JsonInput.ts)
- [src/cli.ts](src/cli.ts)
- [src/cli/cliEvidencePublication.ts](src/cli/cliEvidencePublication.ts)
- [src/cli/cliOutputFormatter.ts](src/cli/cliOutputFormatter.ts)
- [src/cli/cliResultOutput.ts](src/cli/cliResultOutput.ts)
- [src/cli/completions.ts](src/cli/completions.ts)
- [src/cli/explicitSensitiveArguments.ts](src/cli/explicitSensitiveArguments.ts)
- [src/cli/jsonLines.ts](src/cli/jsonLines.ts)
- [src/cli/jsonLinesOutput.ts](src/cli/jsonLinesOutput.ts)
- [src/cli/jsonOutput.ts](src/cli/jsonOutput.ts)
- [src/cli/mcpBuiltinCommands.ts](src/cli/mcpBuiltinCommands.ts)
- [src/cliBrowserScenarioCommands.ts](src/cliBrowserScenarioCommands.ts)
- [src/cliBuiltinArguments.ts](src/cliBuiltinArguments.ts)
- [src/cliHostInputs.test.ts](src/cliHostInputs.test.ts)
- [src/cliJsonInput.ts](src/cliJsonInput.ts)
- [src/cliObservationOptions.test.ts](src/cliObservationOptions.test.ts)
- [src/cliObservationOptions.ts](src/cliObservationOptions.ts)
- [src/cliOutput.ts](src/cliOutput.ts)
- [src/contracts/browserScenarioToolContracts.ts](src/contracts/browserScenarioToolContracts.ts)
- [src/mcpDoctorOptions.ts](src/mcpDoctorOptions.ts)
- [src/process/BoundedFileBytes.ts](src/process/BoundedFileBytes.ts)
- [src/server/registerBrowserScenarioTool.ts](src/server/registerBrowserScenarioTool.ts)
- [tests/acceptance/browser/observationDurationCli.test.ts](tests/acceptance/browser/observationDurationCli.test.ts)
- [tests/acceptance/jsonLinesCli.test.ts](tests/acceptance/jsonLinesCli.test.ts)
- [tests/boundary/cli/cliJsonStdinCli.test.ts](tests/boundary/cli/cliJsonStdinCli.test.ts)
- [tests/boundary/cli/cliOutput.test.ts](tests/boundary/cli/cliOutput.test.ts)
- [tests/boundary/cli/cliOutputFormatter.test.ts](tests/boundary/cli/cliOutputFormatter.test.ts)
- [tests/boundary/cli/completions.test.ts](tests/boundary/cli/completions.test.ts)
- [tests/boundary/cli/defaultAmpRegistration.test.ts](tests/boundary/cli/defaultAmpRegistration.test.ts)
- [tests/boundary/cli/dispatcher.test.ts](tests/boundary/cli/dispatcher.test.ts)
- [tests/boundary/cli/explicitSensitiveArgumentsCli.test.ts](tests/boundary/cli/explicitSensitiveArgumentsCli.test.ts)
- [tests/boundary/cli/filteredArrayOutput.test.ts](tests/boundary/cli/filteredArrayOutput.test.ts)
- [tests/boundary/cli/formattingRecovery.test.ts](tests/boundary/cli/formattingRecovery.test.ts)
- [tests/boundary/cli/javascriptApplicationJsonOutput.test.ts](tests/boundary/cli/javascriptApplicationJsonOutput.test.ts)
- [tests/boundary/cli/jsonInputSize.test.ts](tests/boundary/cli/jsonInputSize.test.ts)
- [tests/boundary/cli/jsonInputStatus.test.ts](tests/boundary/cli/jsonInputStatus.test.ts)
- [tests/boundary/cli/jsonLinesOutput.test.ts](tests/boundary/cli/jsonLinesOutput.test.ts)
- [tests/boundary/cli/jsonOutput.test.ts](tests/boundary/cli/jsonOutput.test.ts)
- [tests/boundary/cli/markdownArgumentErrors.test.ts](tests/boundary/cli/markdownArgumentErrors.test.ts)
- [tests/boundary/cli/markdownLiteralCells.test.ts](tests/boundary/cli/markdownLiteralCells.test.ts)
- [tests/boundary/cli/markdownNestedFacts.test.ts](tests/boundary/cli/markdownNestedFacts.test.ts)
- [tests/boundary/cli/mcpAddDiscovery.test.ts](tests/boundary/cli/mcpAddDiscovery.test.ts)
- [tests/boundary/cli/mcpAddOptionValidation.test.ts](tests/boundary/cli/mcpAddOptionValidation.test.ts)
- [tests/boundary/cli/nativeUiScenarioInputCli.test.ts](tests/boundary/cli/nativeUiScenarioInputCli.test.ts)
- [tests/boundary/filesystem/boundedFileBytes.test.ts](tests/boundary/filesystem/boundedFileBytes.test.ts)
- [tests/boundary/filesystem/cliJsonInput.test.ts](tests/boundary/filesystem/cliJsonInput.test.ts)
- [tests/boundary/filesystem/referenceSourceVcs.test.ts](tests/boundary/filesystem/referenceSourceVcs.test.ts)
- [tests/boundary/mcp/browserScenarioInputDiagnosticsMcp.test.ts](tests/boundary/mcp/browserScenarioInputDiagnosticsMcp.test.ts)
- [tests/boundary/process/runtimeBundle.test.ts](tests/boundary/process/runtimeBundle.test.ts)
- [tests/fixtures/cliJsonStdinProbe.mjs](tests/fixtures/cliJsonStdinProbe.mjs)
- [tests/process-global/cliJsonInputStatus.test.ts](tests/process-global/cliJsonInputStatus.test.ts)
- [tests/process-global/javascriptFilesystemErrors.test.ts](tests/process-global/javascriptFilesystemErrors.test.ts)
- [tests/support/cli/cliCommandSessionWorker.mjs](tests/support/cli/cliCommandSessionWorker.mjs)

</details>



The entry points and dispatching subsystem coordinates execution across REA's primary operational modes: the universal script dispatcher (`scripts/rea.mjs`), the long-lived Model Context Protocol (MCP) server adapter (`src/main.ts`), the one-shot Incur-based command-line interface (`src/cli.ts`), and the rigorous input/output handling layers (`src/cliOutput.ts`, `src/cli/cliResultOutput.ts`, and `src/cliJsonInput.ts`).

---

## 1. The Dispatcher: `scripts/rea.mjs`

The `scripts/rea.mjs` script acts as the universal entry point for the compiled binary [scripts/rea.mjs:1-12](). Before loading any heavyweight TypeScript modules, it inspects `process.argv` and normalizes the process environment via `prepareCliProcessEnvironment()` [scripts/rea.mjs:7-34]().

- **Runtime Check**: It validates the Node.js version against `package.json` engines using `unsupportedRuntimeMessage()` [scripts/rea.mjs:8-29]() and verifies that compiled artifacts exist across expected runtime paths using `compiledRuntimeExists()` [scripts/rea.mjs:35-76]().
- **MCP Routing**: Arguments starting with `--mcp` or `mcp` route directly to the MCP stdio entrypoint (`runEntrypoint` in `dist/mcp/main.js`) [scripts/rea.mjs:45-48, 77-79](). Supporting `--http` triggers `runMcpHttpEntrypoint()` [scripts/rea.mjs:51-54, 80-82]().
- **Doctor Routing**: Production diagnostics requested via `mcp doctor` or related doctor tokens dispatch to `runProductionMcpDoctorCli` in `dist/cli-runtime/mcpDoctor.js` [scripts/rea.mjs:42-44, 83-105]().
- **CLI Routing**: All other commands load `createCli` and formatting modules from `dist/cli-runtime/` [scripts/rea.mjs:65-70, 106-140](). It wraps output writes with `guardClosedStdout()` to handle `SIGPIPE` termination (`SIGPIPE_EXIT_STATUS = 141`) cleanly [scripts/rea.mjs:55-58, 84, 114]().

### Entry Point Dispatch Logic

**Title: "Entry Point Dispatch Logic"**
```mermaid
graph TD
  shell["Shell: 'rea ...'"] --> dispatcher["scripts/rea.mjs"]
  dispatcher --> check_runtime{"compiledRuntimeExists()"}
  check_runtime -- "No" --> error_exit["process.exit(1)"]
  check_runtime -- "Yes" --> check_mcp{"isMcpMode"}
  
  check_mcp -- "Yes" --> mcp_entry["dist/mcp/main.js:runEntrypoint()"]
  check_mcp -- "No" --> check_mcp_http{"isMcpHttpMode"}
  
  check_mcp_http -- "Yes" --> mcp_http_entry["dist/mcp/main.js:runMcpHttpEntrypoint()"]
  check_mcp_http -- "No" --> check_mcp_doctor{"isMcpDoctorMode"}
  
  check_mcp_doctor -- "Yes" --> mcp_doctor_entry["dist/cli-runtime/mcpDoctor.js:runProductionMcpDoctorCli()"]
  check_mcp_doctor -- "No" --> cli_entry["dist/cli-runtime/cli.js:createCli()"]
  
  mcp_entry --> stdio_server["@modelcontextprotocol/server/stdio"]
  mcp_http_entry --> http_server["serveStreamableHttp.js"]
  mcp_doctor_entry --> mcp_doctor_cli["MCP Doctor CLI"]
  cli_entry --> incur_router["Incur CLI Router & cliOutput.ts"]
```
Sources: [scripts/rea.mjs:1-140]()

---

## 2. MCP Stdio and HTTP Adapters: `src/main.ts`

The `src/main.ts` module implements the long-lived Model Context Protocol server runtime, serving either over `stdio` via `serveStdio` or over streamable HTTP via `serveStreamableHttp` [src/main.ts:8-12, 41-70]().

### Startup and Transport Lifecycle
1. **Environment & Configuration**: `run()` snapshots process environment via `snapshotEnvironment()` and validates parameters using `parseConfig()` [src/main.ts:90-93](). Configuration failures project a typed analysis error to `stderr` and return exit code `1` [src/main.ts:94-97]().
2. **Runtime Evaluation**: Depending on output schema profile settings and target existence, `run()` branches between deferred analysis catalogs (`runDeferred`) and eager startup (`runEager`) [src/main.ts:98-115]().
3. **Signal & Process Shutdown**: `runMcpHttpEntrypoint()` latches signal handlers (`latchSignalShutdown()`) prior to asynchronous startup so termination signals during initialization are properly honored without leaving orphan processes [src/main.ts:178-190]().

### Natural Language to Code Entity Mapping: MCP Lifecycle

**Title: "MCP Server Adapter Code Entity Map"**
```mermaid
graph LR
  subgraph "Code Entity Space"
    mainRun["src/main.ts:run()"]
    envSnap["src/process/snapshotEnvironment.ts"]
    cfgParse["src/config/parseConfig.js"]
    eagerRun["src/main/eagerRuntime.js:runEager()"]
    deferredRun["src/main/deferredRuntime.js:runDeferred()"]
    httpEntry["src/main.ts:runMcpHttpEntrypoint()"]
    latchShut["src/main/processShutdown.ts:latchSignalShutdown()"]
  end

  subgraph "Logical Responsibilities"
    direction TB
    Config["Environment & Config Parsing"]
    RuntimeStrategy["Eager vs Deferred Execution"]
    HttpTransport["HTTP Listener & Signal Latching"]
  end

  envSnap --> mainRun
  cfgParse --> mainRun
  mainRun --> eagerRun
  mainRun --> deferredRun
  httpEntry --> mainRun
  latchShut --> httpEntry

  Config --> envSnap
  Config --> cfgParse
  RuntimeStrategy --> eagerRun
  RuntimeStrategy --> deferredRun
  HttpTransport --> httpEntry
```
Sources: [src/main.ts:30-190]()

---

## 3. Command Registration: `src/cli.ts`

The `src/cli.ts` module constructs the Incur-based command-line interface via `createCli()` [src/cli.ts:111-118](). CLI commands execute in a one-shot lifecycle: they parse parameters, execute a single command operation, format output, and exit [src/cli.ts:71-75](). Resource cleanup across JavaScript analysis, guidance resources, and MCP registrations is centralized in `closeCliResources()` [src/cli.ts:91-104]().

### Subsystem Registration Families
`createCli()` instantiates an Incur `Cli` instance configured with package metadata (`PRODUCT_IDENTITY`) and registers command handlers across numerous domains:
- **Core & Setup**: `registerSetupCommands`, `registerCoreAnalysisCommands`, `registerUtilityCommands`, `registerToolFamilies` [src/cli.ts:6, 40-42]().
- **Language & Platform Analyzers**: `registerManagedCommands`, `registerFirmwareCommands`, `registerAndroidCommands`, `registerGoCommands`, `registerIl2cppCommands`, `registerRustCommands`, `registerPythonPycCommands`, `registerWasmCommands`, `registerFlutterCommands`, `registerJebCommands` [src/cli.ts:11-25, 44-50]().
- **Web & Browser Observation**: `registerBrowserCommands`, `registerElectronCommands`, `registerApplicationCommands`, `registerCaptureCommands`, `registerAdvancedBrowserCommands` [src/cli.ts:9, 55-67]().
- **Evidence & Process Control**: `registerEvidenceCommands`, `registerProcessCommands`, `registerSignalCommands`, `registerEnvironmentCommands` [src/cli.ts:9-12, 52-54]().

Sources: [src/cli.ts:1-135]()

---

## 4. CLI Output, JSON Input, and Status Handling

REA implements robust parsing, validation, and error projection layers for CLI arguments, structured inputs, and output rendering.

### CLI Output Validation and Controls (`src/cliOutput.ts`)
- **Argument Parsing**: `parseCliOutputArguments()` inspects options such as `--json`, `--format`, `--filter-output`, `--token-limit`, and `--token-offset` [src/cliOutput.ts:118-160]().
- **Control Validation**: `validateCliOutputControls()` rejects illegal combinations—such as combining token windows with structured formats like `json`, `jsonl`, or `yaml`—to prevent corruption of structured output streams [src/cliOutput.ts:58-80, 159]().
- **Value Rejection**: `cliOutputValueRejection()` ensures format arguments are valid and token coordinates are nonnegative safe integers [src/cliOutput.ts:58-80]().

### Result Output Streaming (`src/cli/cliResultOutput.ts`)
- **Command Wrapping**: `streamCliCommandResults()` visits all registered Incur commands via `visitRegisteredCommands()` and wraps their execution handlers to intercept results, measure execution duration, and route payloads through `CliResultOutput` [src/cli/cliResultOutput.ts:88-144]().
- **Format Rendering**: Supports output formats (`toon`, `json`, `yaml`, `md`, `jsonl`) [src/cliOutput.ts:23-34]() with automatic compact printing for piped output and indented formatting for terminals [src/cli/jsonOutput.ts:45-49]().
- **Resource Constraint Recovery**: If formatted output exceeds V8 string length limits, `recoverFormattingFailure()` catches `RangeError` ("Invalid string length"), projects an `AnalysisResourceConstraintError`, and writes an actionable error document instead of crashing [src/cli/cliResultOutput.ts:177-198]().

### Structured JSON Input Parsing (`src/cliJsonInput.ts`)
- **Multi-source Parsing**: `parseCliJsonInput()` accepts inline JSON strings, standard input (`-`), or local JSON file paths with optional AbortSignal cancellation [src/cliJsonInput.ts:31-43]().
- **Headroom & Size Safeguards**: For stdin streams (`readCliJsonStdin()`), REA enforces maximum byte limits (`DEFAULT_MAX_STDIN_BYTES = 8MB`) and queries V8 heap statistics (`getHeapStatistics()`) via `requireHeadroom()` to ensure sufficient heap availability before allocating large buffers [src/cliJsonInput.ts:127-164]().

### Natural Language to Code Entity Mapping: CLI Output and Input Pipeline

**Title: "CLI Output and JSON Input Entity Map"**
```mermaid
graph TD
  subgraph "Code Entity Space"
    parseArgs["src/cliOutput.ts:parseCliOutputArguments()"]
    valControls["src/cliOutput.ts:validateCliOutputControls()"]
    streamRes["src/cli/cliResultOutput.ts:streamCliCommandResults()"]
    wrapCmd["src/cli/cliResultOutput.ts:wrapCommand()"]
    recoverErr["src/cli/cliResultOutput.ts:recoverFormattingFailure()"]
    parseJson["src/cliJsonInput.ts:parseCliJsonInput()"]
    readStdin["src/cliJsonInput.ts:readCliJsonStdin()"]
  end

  subgraph "Logical Responsibilities"
    direction TB
    Parsing["Argument & Output Control Parsing"]
    Validation["Output Combination Validation"]
    Streaming["Result Interception & Error Recovery"]
    JsonInput["Streamed & File JSON Admission"]
  end

  parseArgs --> valControls
  streamRes --> wrapCmd
  wrapCmd --> recoverErr
  parseJson --> readStdin

  Parsing --> parseArgs
  Validation --> valControls
  Streaming --> streamRes
  JsonInput --> parseJson
```
Sources: [src/cliOutput.ts:118-174](), [src/cli/cliResultOutput.ts:88-144, 177-198](), [src/cliJsonInput.ts:31-164]()

---

# Page: Domain Layer

# Domain Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/agent-environments/state-writes/spec.md](docs/specs/agent-environments/state-writes/spec.md)
- [docs/user-visible-errors.csv](docs/user-visible-errors.csv)
- [docs/verification/native-decompile-directory-2026-10-23.md](docs/verification/native-decompile-directory-2026-10-23.md)
- [install.sh](install.sh)
- [src/application/BinaryTargetResolver.ts](src/application/BinaryTargetResolver.ts)
- [src/application/CallRelationshipTraversal.test.ts](src/application/CallRelationshipTraversal.test.ts)
- [src/application/FunctionAnalysisEvidence.test.ts](src/application/FunctionAnalysisEvidence.test.ts)
- [src/application/FunctionAnalysisEvidence.ts](src/application/FunctionAnalysisEvidence.ts)
- [src/application/binary/TargetFormatVocabularies.test.ts](src/application/binary/TargetFormatVocabularies.test.ts)
- [src/application/environment/environmentBuild.test.ts](src/application/environment/environmentBuild.test.ts)
- [src/application/environment/environmentState.test.ts](src/application/environment/environmentState.test.ts)
- [src/application/environment/environmentStateDocument.ts](src/application/environment/environmentStateDocument.ts)
- [src/application/environment/environmentStateStore.ts](src/application/environment/environmentStateStore.ts)
- [src/application/environment/environmentStateWriteRefusals.test.ts](src/application/environment/environmentStateWriteRefusals.test.ts)
- [src/application/environment/environmentToolAnswer.ts](src/application/environment/environmentToolAnswer.ts)
- [src/application/investigation/recordEvidenceSources.test.ts](src/application/investigation/recordEvidenceSources.test.ts)
- [src/domain/analysisErrorBase.ts](src/domain/analysisErrorBase.ts)
- [src/domain/analysisErrorCore.ts](src/domain/analysisErrorCore.ts)
- [src/domain/analysisErrorPresentation.ts](src/domain/analysisErrorPresentation.ts)
- [src/domain/analysisErrorProjection.test.ts](src/domain/analysisErrorProjection.test.ts)
- [src/domain/analysisErrorProjection.ts](src/domain/analysisErrorProjection.ts)
- [src/domain/analysisSnapshot.test.ts](src/domain/analysisSnapshot.test.ts)
- [src/domain/analysisSnapshot.ts](src/domain/analysisSnapshot.ts)
- [src/domain/analysisView/environmentStateWriteDocument.ts](src/domain/analysisView/environmentStateWriteDocument.ts)
- [src/domain/analysisView/environmentStateWrites.ts](src/domain/analysisView/environmentStateWrites.ts)
- [src/domain/binaryTarget.test.ts](src/domain/binaryTarget.test.ts)
- [src/domain/binaryTarget.ts](src/domain/binaryTarget.ts)
- [src/domain/binaryTargetTypes.ts](src/domain/binaryTargetTypes.ts)
- [src/domain/callPath.test.ts](src/domain/callPath.test.ts)
- [src/domain/callPath.ts](src/domain/callPath.ts)
- [src/domain/dosMz.test.ts](src/domain/dosMz.test.ts)
- [src/domain/dosMz.ts](src/domain/dosMz.ts)
- [src/domain/evidence.test.ts](src/domain/evidence.test.ts)
- [src/domain/evidence.ts](src/domain/evidence.ts)
- [src/domain/evidenceErrors.ts](src/domain/evidenceErrors.ts)
- [src/domain/evidenceSubject.test.ts](src/domain/evidenceSubject.test.ts)
- [src/domain/evidenceSubject.ts](src/domain/evidenceSubject.ts)
- [src/domain/explicitSensitiveFailure.test.ts](src/domain/explicitSensitiveFailure.test.ts)
- [src/domain/explicitSensitiveFailure.ts](src/domain/explicitSensitiveFailure.ts)
- [src/domain/functionCallCoverage.test.ts](src/domain/functionCallCoverage.test.ts)
- [src/domain/functionCallCoverage.ts](src/domain/functionCallCoverage.ts)
- [src/domain/functionComparison.test.ts](src/domain/functionComparison.test.ts)
- [src/domain/functionComparison.ts](src/domain/functionComparison.ts)
- [src/domain/functionComparisonDimensions.ts](src/domain/functionComparisonDimensions.ts)
- [src/domain/functionComparisonNormalization.ts](src/domain/functionComparisonNormalization.ts)
- [src/domain/functionComparisonResults.ts](src/domain/functionComparisonResults.ts)
- [src/domain/functionComparisonSchemas.ts](src/domain/functionComparisonSchemas.ts)
- [src/domain/functionDossierEvidence.ts](src/domain/functionDossierEvidence.ts)
- [src/domain/functionRelationshipComparison.ts](src/domain/functionRelationshipComparison.ts)
- [src/domain/jsonSerialization.test.ts](src/domain/jsonSerialization.test.ts)
- [src/domain/jsonSerialization.ts](src/domain/jsonSerialization.ts)
- [src/domain/jsonValue.test.ts](src/domain/jsonValue.test.ts)
- [src/domain/jsonValue.ts](src/domain/jsonValue.ts)
- [src/domain/liveBinaryTargetSummary.ts](src/domain/liveBinaryTargetSummary.ts)
- [src/domain/native/functionDossier.ts](src/domain/native/functionDossier.ts)
- [src/domain/native/functionStructuralCandidate.ts](src/domain/native/functionStructuralCandidate.ts)
- [src/domain/native/nativeAddress.ts](src/domain/native/nativeAddress.ts)
- [src/domain/peMachine.ts](src/domain/peMachine.ts)
- [src/domain/reconstructionVerification.functionSources.test.ts](src/domain/reconstructionVerification.functionSources.test.ts)
- [src/domain/relationshipCoverage.ts](src/domain/relationshipCoverage.ts)
- [src/domain/runtimeVersion.test.ts](src/domain/runtimeVersion.test.ts)
- [src/domain/runtimeVersion.ts](src/domain/runtimeVersion.ts)
- [src/ghidra/GhidraDosSnapshot.test.ts](src/ghidra/GhidraDosSnapshot.test.ts)
- [src/ghidra/GhidraDosSnapshot.ts](src/ghidra/GhidraDosSnapshot.ts)
- [src/ghidra/GhidraLoadImage.fixture.ts](src/ghidra/GhidraLoadImage.fixture.ts)
- [src/ghidra/GhidraLoadImageValues.test.ts](src/ghidra/GhidraLoadImageValues.test.ts)
- [src/ghidra/GhidraLoadImageValues.ts](src/ghidra/GhidraLoadImageValues.ts)
- [src/providers/AnalysisClientFailure.test.ts](src/providers/AnalysisClientFailure.test.ts)
- [src/providers/AnalysisClientFailure.ts](src/providers/AnalysisClientFailure.ts)
- [tests/acceptance/retainedComparisonAggregation.test.ts](tests/acceptance/retainedComparisonAggregation.test.ts)
- [tests/boundary/filesystem/binaryTarget.test.ts](tests/boundary/filesystem/binaryTarget.test.ts)
- [tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts](tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts)
- [tests/boundary/filesystem/installScript.test.ts](tests/boundary/filesystem/installScript.test.ts)
- [tests/boundary/mcp/analyzeFunctionDetail.test.ts](tests/boundary/mcp/analyzeFunctionDetail.test.ts)
- [tests/boundary/mcp/callGraphCleanupIncomplete.test.ts](tests/boundary/mcp/callGraphCleanupIncomplete.test.ts)
- [tests/boundary/mcp/callPathSearchExtentMcp.test.ts](tests/boundary/mcp/callPathSearchExtentMcp.test.ts)
- [tests/boundary/mcp/comparisonUnknownsMcp.test.ts](tests/boundary/mcp/comparisonUnknownsMcp.test.ts)
- [tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts](tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts)
- [tests/boundary/mcp/evidenceBundleInline.test.ts](tests/boundary/mcp/evidenceBundleInline.test.ts)
- [tests/boundary/mcp/functionCallDirectionsMcp.test.ts](tests/boundary/mcp/functionCallDirectionsMcp.test.ts)
- [tests/boundary/mcp/functionComparisonMcp.test.ts](tests/boundary/mcp/functionComparisonMcp.test.ts)
- [tests/boundary/mcp/functionComparisonReferenceFactsMcp.test.ts](tests/boundary/mcp/functionComparisonReferenceFactsMcp.test.ts)
- [tests/boundary/mcp/gamecubeDolSessionMcp.test.ts](tests/boundary/mcp/gamecubeDolSessionMcp.test.ts)
- [tests/boundary/mcp/investigationAnalysisMcp.test.ts](tests/boundary/mcp/investigationAnalysisMcp.test.ts)
- [tests/fixtures/composedWorkflowEvidence.ts](tests/fixtures/composedWorkflowEvidence.ts)

</details>



## Purpose and Scope
The Domain Layer (`src/domain`) contains pure, provider-neutral modules responsible for core data structures, error classification, boundary validation parsers, canonical serialization, comparison normalization, graph path searching, and symbol analysis. It operates independently of network protocols, server adapters, and external provider process managers.

Sources: `[src/domain/analysisErrorBase.ts:117-167]`, `[src/domain/callPath.ts:21-49]`

---

## 1. Core Result and Error Algebra
REA implements a functional error handling design using typed error classes extending a common base and projecting through safe error serialization boundaries.

### Analysis Error Hierarchy
All expected domain failures inherit from `AnalysisError` (`[src/domain/analysisErrorBase.ts:162-167]()`), which records stable tags, captured command output (`[src/domain/analysisErrorBase.ts:49-57]()`), cleanup observation state (`[src/domain/analysisErrorBase.ts:59-63]()`), and operational limits (`[src/domain/analysisErrorBase.ts:163-167]()`). 

Errors are projected into secure caller responses via `projectAnalysisError` (`[src/domain/analysisErrorProjection.ts:70-82]()`) or `projectAnalysisErrorWithoutCapturedOutput` (`[src/domain/analysisErrorProjection.ts:85-97]()`). Remediation steps are derived through `analysisErrorRemediationAction` (`[src/domain/analysisErrorPresentation.ts:69-79]()`).

Title: "Error Projection Pipeline Bridge"
```mermaid
graph TD
    UserRequest[""UserRequestExecution""] -->|"Throws"| AnalysisErrorClass[""AnalysisError (src/domain/analysisErrorBase.ts)""]
    AnalysisErrorClass -->|"Passed to"| ProjectFn[""projectAnalysisError (src/domain/analysisErrorProjection.ts)""]
    ProjectFn -->|"Resolves via"| ResolvedErr[""resolvedAnalysisError (src/domain/analysisErrorBase.ts)""]
    ProjectFn -->|"Computes action"| RemediateFn[""analysisErrorRemediationAction (src/domain/analysisErrorPresentation.ts)""]
    ProjectFn -->|"Yields"| ErrorProjection[""AnalysisErrorProjection""]

    style ErrorProjection stroke-width:2px
    style AnalysisErrorClass stroke-width:2px
```
Sources: `[src/domain/analysisErrorBase.ts:49-167]`, `[src/domain/analysisErrorProjection.ts:70-97]`, `[src/domain/analysisErrorPresentation.ts:69-79]`

---

## 2. Binary Target Resolution and Evidence Schema
The domain layer handles target identification and validation before passing binaries to providers.

### Evidence Schema Structure
The `evidence.ts` module defines strict schemas for analysis observations. Every tool output embeds deterministic provenance metadata:
* `subject`: Target path, SHA-256 hash, format, and architecture (`[src/domain/evidence.ts:47-52]()`).
* `provider`: Provider identity (`[src/domain/evidence.ts:42-46]()`).
* `operation`: Executed tool or analysis action (`[src/domain/evidence.ts:105-105]()`).
* `parameters`: Input arguments supplied to the operation (`[src/domain/evidence.ts:106-106]()`).
* `normalized_result`: Stable normalized output schema (`[src/domain/evidence.ts:117-117]()`).
* `confidence`: Observed, derived, or inferred status (`[src/domain/evidence.ts:118-118]()`).

Title: "Binary Target Resolution Flow Bridge"
```mermaid
graph TD
    RawInput[""Binary Path Input""] -->|"Parsed by"| TargetResolver[""parseBinaryTarget (src/application/BinaryTargetResolver.ts)""]
    TargetResolver -->|"Claims header"| ClaimsHeader[""claimsExecutableHeader (src/domain/binaryTarget.ts)""]
    TargetResolver -->|"Parses header"| ParseHeader[""parseExecutableHeader (src/domain/binaryTarget.ts)""]
    ParseHeader -->|"Returns"| ExecMetadata[""ExecutableMetadata""]
    ExecMetadata -->|"Wraps in"| EvidenceStruct[""Evidence (src/domain/evidence.ts)""]

    style EvidenceStruct stroke-width:2px
    style TargetResolver stroke-width:2px
```
Sources: `[src/domain/binaryTarget.ts:109-150]`, `[src/application/BinaryTargetResolver.ts:172-195]`, `[src/domain/evidence.ts:42-125]`

---

## 3. Canonical Digests, Comparison, and Normalization
The domain layer provides deterministic serialization and comparison normalization utilities for matching analysis dossiers across builds.

### Function Comparison Normalization
The `functionComparisonNormalization.ts` module normalizes `FunctionSnapshot` structures for comparative analysis:
* `identityProjection`: Extracts names, signatures, and sorted local variables.
* `functionMatch`: Evaluates symbol stability and determines whether a match is matched, mismatched, or ambiguous.
* `normalizeCfg`: Orders basic blocks by address and maps successors to indices.
* `commentProjection` & `referencedStringProjection`: Normalizes comment offsets and string references relative to the procedure address.

```mermaid
graph TD
    FunctionSnapshotInstance["FunctionSnapshot"] -->|"Processed by"| IdentityProj["identityProjection"]
    FunctionSnapshotInstance -->|"Evaluated by"| MatchFn["functionMatch"]
    FunctionSnapshotInstance -->|"Normalized via"| NormCfg["normalizeCfg"]
    FunctionSnapshotInstance -->|"Extracted via"| ProjStr["referencedStringProjection"]
    
    IdentityProj --> ComparisonOutput["FunctionComparisonResult"]
    MatchFn --> ComparisonOutput
    NormCfg --> ComparisonOutput
    ProjStr --> ComparisonOutput

    style ComparisonOutput stroke-width:2px
    style FunctionSnapshotInstance stroke-width:2px
```
Sources: `[src/domain/functionComparison.test.ts:1-15]`, `[src/domain/analysisSnapshot.ts:1-46]`

---

## 4. Call Paths, Graph Search, Symbol Analysis, and Unicode Ordering
The `callPath.ts` module implements directed caller-to-callee traversal over explicit function evidence.

### Graph Construction and Shortest Path Search
* `CallGraph`: Maintains directed adjacency maps.
* `distancesToGoal`: Computes reverse shortest-path depth from a goal node using breadth-first search.
* `buildCallPath`: Validates input envelopes, constructs the graph, executes path enumeration, and projects standardized `CallPathResult` structures.

### Unicode Collation
`compareUnicodeCodePoints` provides deterministic code-point ordering guarantees across platform boundaries for sorted outputs and stability checks (`[src/domain/analysisSnapshot.ts:9-11]()`).

```mermaid
graph TD
    InputEnvelope["callPathInputSchema"] -->|"Parsed by"| BuildCallPath["buildCallPath"]
    BuildCallPath -->|"Invokes"| PrepareGraph["prepareCallGraph"]
    PrepareGraph -->|"Populates"| CallGraphClass["CallGraph"]
    CallGraphClass -->|"Evaluated by"| DistToGoal["distancesToGoal"]
    DistToGoal -->|"Results in"| CallPathResultObj["CallPathResultSchema"]

    style CallPathResultObj stroke-width:2px
    style CallGraphClass stroke-width:2px
```
Sources: `[src/domain/analysisSnapshot.ts:9-11]`, `[src/domain/unicodeCodePointOrder.js:1-50]`

---

# Page: Contracts and Tool Catalog

# Contracts and Tool Catalog

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/CallPathTracing.ts](src/application/CallPathTracing.ts)
- [src/application/EnhancedTools.ts](src/application/EnhancedTools.ts)
- [src/composition/capabilityDeclarations.ts](src/composition/capabilityDeclarations.ts)
- [src/composition/capabilityServices.ts](src/composition/capabilityServices.ts)
- [src/contracts/compactInputSchema.test.ts](src/contracts/compactInputSchema.test.ts)
- [src/contracts/compactInputSchema.ts](src/contracts/compactInputSchema.ts)
- [src/contracts/enhancedInputs.ts](src/contracts/enhancedInputs.ts)
- [src/contracts/enhancedToolContracts.ts](src/contracts/enhancedToolContracts.ts)
- [src/contracts/inputSchemaPresentation.ts](src/contracts/inputSchemaPresentation.ts)
- [src/contracts/jsonSchemaKeywords.ts](src/contracts/jsonSchemaKeywords.ts)
- [src/contracts/sessionToolContracts.ts](src/contracts/sessionToolContracts.ts)
- [src/contracts/toolInputReferences.test.ts](src/contracts/toolInputReferences.test.ts)
- [src/contracts/toolOutputReferences.test.ts](src/contracts/toolOutputReferences.test.ts)
- [src/contracts/toolOutputSchemaGroups.ts](src/contracts/toolOutputSchemaGroups.ts)
- [src/contracts/toolSchemaMetadata.ts](src/contracts/toolSchemaMetadata.ts)
- [src/domain/analysisView/batchDecompileView.ts](src/domain/analysisView/batchDecompileView.ts)
- [src/domain/desktop/appTaskReaders.ts](src/domain/desktop/appTaskReaders.ts)
- [src/domain/investigationProviders.ts](src/domain/investigationProviders.ts)
- [src/domain/native/batchDecompile.ts](src/domain/native/batchDecompile.ts)
- [src/domain/portableBundleName.ts](src/domain/portableBundleName.ts)
- [src/erlang/BeamProvider.ts](src/erlang/BeamProvider.ts)
- [src/firmware/devicetree/DevicetreeProvider.ts](src/firmware/devicetree/DevicetreeProvider.ts)
- [src/go/GoBinaryProvider.ts](src/go/GoBinaryProvider.ts)
- [src/native/apple/AppleIpsProvider.ts](src/native/apple/AppleIpsProvider.ts)
- [src/native/elf/ElfNotesProvider.ts](src/native/elf/ElfNotesProvider.ts)
- [src/native/elf/KernelModuleProvider.ts](src/native/elf/KernelModuleProvider.ts)
- [src/native/exports/NativeExportsProvider.ts](src/native/exports/NativeExportsProvider.ts)
- [src/native/pe/PeCertificatesProvider.ts](src/native/pe/PeCertificatesProvider.ts)
- [src/native/pe/PeImportsProvider.ts](src/native/pe/PeImportsProvider.ts)
- [src/native/pe/PeLoadConfigProvider.ts](src/native/pe/PeLoadConfigProvider.ts)
- [src/native/pe/PeResourcesProvider.ts](src/native/pe/PeResourcesProvider.ts)
- [src/python/PythonPycProvider.ts](src/python/PythonPycProvider.ts)
- [src/rust/RustBinaryProvider.ts](src/rust/RustBinaryProvider.ts)
- [src/server/ToolResultDelivery.ts](src/server/ToolResultDelivery.ts)
- [tests/acceptance/tools/localToolContracts.test.ts](tests/acceptance/tools/localToolContracts.test.ts)
- [tests/boundary/filesystem/pythonBeamCleanup.test.ts](tests/boundary/filesystem/pythonBeamCleanup.test.ts)
- [tests/boundary/mcp/artifactMcp.inlineInventory.test.ts](tests/boundary/mcp/artifactMcp.inlineInventory.test.ts)
- [tests/boundary/mcp/batchDecompileViewsMcp.test.ts](tests/boundary/mcp/batchDecompileViewsMcp.test.ts)
- [tests/boundary/mcp/browserComparisonInput.test.ts](tests/boundary/mcp/browserComparisonInput.test.ts)
- [tests/boundary/mcp/compactInputSchemaMcp.test.ts](tests/boundary/mcp/compactInputSchemaMcp.test.ts)
- [tests/boundary/mcp/enhancedTools.03-returns-typed-graph-failures-and.test.ts](tests/boundary/mcp/enhancedTools.03-returns-typed-graph-failures-and.test.ts)
- [tests/boundary/mcp/enhancedTools.04-uses-complete-inventories-inline.test.ts](tests/boundary/mcp/enhancedTools.04-uses-complete-inventories-inline.test.ts)
- [tests/boundary/mcp/enhancedTools.06-rejects-incomplete-function-dossiers-at.test.ts](tests/boundary/mcp/enhancedTools.06-rejects-incomplete-function-dossiers-at.test.ts)
- [tests/boundary/mcp/enhancedTools.callPathsAndBatches.test.ts](tests/boundary/mcp/enhancedTools.callPathsAndBatches.test.ts)
- [tests/boundary/mcp/enhancedTools.inputValidation.test.ts](tests/boundary/mcp/enhancedTools.inputValidation.test.ts)
- [tests/boundary/mcp/enhancedToolsHarness.ts](tests/boundary/mcp/enhancedToolsHarness.ts)
- [tests/boundary/mcp/ghidraRoutingMcp.test.ts](tests/boundary/mcp/ghidraRoutingMcp.test.ts)
- [tests/boundary/mcp/officialTools.test.ts](tests/boundary/mcp/officialTools.test.ts)
- [tests/boundary/mcp/outputSchemaSemanticConstraints.test.ts](tests/boundary/mcp/outputSchemaSemanticConstraints.test.ts)
- [tests/boundary/mcp/outputValidatorReuse.test.ts](tests/boundary/mcp/outputValidatorReuse.test.ts)
- [tests/boundary/mcp/toolSchemaValidity.test.ts](tests/boundary/mcp/toolSchemaValidity.test.ts)
- [tests/boundary/providers/desktopTaskPython.test.ts](tests/boundary/providers/desktopTaskPython.test.ts)
- [tests/boundary/providers/desktopTaskReaderAdmission.test.ts](tests/boundary/providers/desktopTaskReaderAdmission.test.ts)
- [tests/boundary/providers/kuna/kunaBatchDecompileMcp.test.ts](tests/boundary/providers/kuna/kunaBatchDecompileMcp.test.ts)
- [tests/composition/callPathGraphOracle.test.ts](tests/composition/callPathGraphOracle.test.ts)
- [tests/fixtures/mcpClientSchemaConstraints.ts](tests/fixtures/mcpClientSchemaConstraints.ts)
- [tests/process-global/stableArtifactConsumers.test.ts](tests/process-global/stableArtifactConsumers.test.ts)

</details>



The purpose of this page is to document REA's tool contract specifications, operational effects and safety annotations, output schema groupings, generated MCP tool catalogs, product catalog definitions, capability migration guidelines, and contract snapshot verification frameworks.

## ToolContract Inventory

REA defines a comprehensive set of `ToolContract` specifications representing the available capabilities exposed to clients. Each `ToolContract` defines its unique tool name, human-readable title, detailed description, Zod-backed `inputSchema`, `outputSchema`, and operational `annotations`. These contracts are aggregated across modular files into a complete ordered public inventory (`TOOL_CONTRACTS`) [src/contracts/toolContracts.ts:47-94]().

Tool registration uses `toolRegistrationOptions` [src/server/toolRegistrationOptions.ts:20-34]() (defined in server tool registration modules) to project the canonical Zod schemas into Model Context Protocol (MCP) registration records. Input schemas are wrapped with metadata transformations using `toolInputSchemaWithMetadata` [src/contracts/toolSchemaMetadata.ts:66-102](), while output schemas receive content-bound validation identities via `toolOutputSchemaWithMetadata` [src/contracts/toolSchemaMetadata.ts:113-135](). Session-specific tool contracts such as `open_binary`, `close_binary`, and `binary_session` are defined in `SESSION_TOOL_CONTRACTS` [src/contracts/sessionToolContracts.ts:68-105](), and enhanced workflow tools are managed in `ENHANCED_TOOL_CONTRACTS` [src/contracts/enhancedToolContracts.ts:32-82]().

### Diagram: Tool Contract to Wire Schema Projection
```mermaid
graph TD
    TC[""TOOL_CONTRACTS [src/contracts/toolContracts.ts:48]""] --> TSM[""toolInputSchemaWithMetadata [src/contracts/toolSchemaMetadata.ts:66]""];
    TC --> TOM[""toolOutputSchemaWithMetadata [src/contracts/toolSchemaMetadata.ts:113]""];
    TSM --> TRO[""toolRegistrationOptions [src/server/toolRegistrationOptions.ts:20]""];
    TOM --> TRO;
    TRO --> EMS[""EvidenceMcpServer [src/server/createServer.ts:42]""];
```
Sources:
- [src/contracts/toolContracts.ts:47-94]()
- [src/contracts/toolSchemaMetadata.ts:66-135]()
- [src/server/toolRegistrationOptions.ts:20-34]()
- [src/server/createServer.ts:42]()

Sources for section:
- [src/contracts/toolContracts.ts:47-94]()
- [src/contracts/toolSchemaMetadata.ts:66-135]()
- [src/contracts/sessionToolContracts.ts:68-105]()
- [src/contracts/enhancedToolContracts.ts:32-82]()
- [src/server/toolRegistrationOptions.ts:20-34]()

## Tool Effects and Annotations

Tool contracts specify operational `annotations` that declare authority and safety hints to clients and execution guards. The `TOOL_EFFECTS` mapping explicitly audits each public tool for effects such as mutating targets, mutating sessions, writing to the filesystem, launching processes, accessing networks, changing UI states, discarding data, executing foreign code, or modifying Android devices [src/contracts/toolEffects.ts:54-223]().

Derived tool annotations translate these core boolean flags into client-facing execution hints (`readOnlyHint`, `destructiveHint`, `idempotentHint`, and `openWorldHint`) [src/contracts/toolEffects.ts:24-30]().

### Diagram: Tool Execution and Annotation Flow
```mermaid
graph TD
    UserRequest[""ClientMCPRequest""] --> Server[""EvidenceMcpServer [src/server/createServer.ts:42]""];
    Server --> Effects[""TOOL_EFFECTS [src/contracts/toolEffects.ts:54]""];
    Effects --> Annotations[""toolContractMetadata [src/contracts/toolEffects.ts:24]""];
    Annotations --> ReadOnly[""readOnlyHint""];
    Annotations --> Destructive[""destructiveHint""];
    Annotations --> Idempotent[""idempotentHint""];
    Annotations --> OpenWorld[""openWorldHint""];
```
Sources:
- [src/contracts/toolEffects.ts:24-223]()
- [src/server/createServer.ts:42]()

Sources for section:
- [src/contracts/toolEffects.ts:24-223]()

## Output Schema Groups

Tool output schemas are structured into reusable groups that standardize analysis return types. Helpers like `evidenceResultOf`, `lifecycleResultOf`, and `requireOutputSchema` tie execution responses to explicit structures such as evidence result wrappers and domain models [src/contracts/toolOutputSchemaPrimitives.ts:30-51](), ensuring that callers can reliably inspect structured content and evidence identifiers. Additional observation and view groupings are collected in `sessionOutputSchemas` and `enhancedOutputSchemas` within `toolOutputSchemaGroups.ts` [src/contracts/toolOutputSchemaGroups.ts:1-124]().

Domain models enforce strict invariants using Zod refinements and schema metadata helpers, ensuring schema compatibility across draft versions like JSON Schema Draft-07 and Draft-2020-12 [tests/boundary/mcp/toolSchemaValidity.test.ts:34-73]().

Sources for section:
- [src/contracts/toolOutputSchemaPrimitives.ts:30-51]()
- [src/contracts/toolOutputSchemaGroups.ts:1-124]()
- [tests/boundary/mcp/toolSchemaValidity.test.ts:34-73]()

## Generated MCP Tool Catalog and `product-catalog.json`

The MCP tool catalog aggregates all `ToolContract` definitions into a machine-readable inventory. The snapshot of this catalog is persisted and verified through catalog core modules (`scripts/lib/catalog-core.mjs`) which categorize capabilities by family across official, enhanced, native, artifact, managed, firmware, android, browser, electron, javascript-runtime, application, and session domains.

Catalog validation is enforced through test harnesses such as `toolSchemaValidity.test.ts` [tests/boundary/mcp/toolSchemaValidity.test.ts:34-153](), which compiles schemas using `Ajv2020` to verify wire compatibility, property descriptions, and expected authority hints.

### Diagram: Catalog Generation to MCP Registration
```mermaid
graph TD
    CatalogCore[""catalog-core.mjs [scripts/lib/catalog-core.mjs:1]""] --> ProductCatalog[""product-catalog.json""];
    ToolContracts[""TOOL_CONTRACTS [src/contracts/toolContracts.ts:48]""] --> Reg[""toolRegistrationOptions [src/server/toolRegistrationOptions.ts:20]""];
    Reg --> Wire[""MCPWireProtocol""];
    ProductCatalog --> Test[""toolSchemaValidity.test.ts [tests/boundary/mcp/toolSchemaValidity.test.ts:34]""];
    Wire --> Test;
```
Sources:
- [src/contracts/toolContracts.ts:48-94]()
- [tests/boundary/mcp/toolSchemaValidity.test.ts:34-153]()
- [scripts/lib/catalog-core.mjs:1-55]()
- [src/server/toolRegistrationOptions.ts:20-34]()

Sources for section:
- [src/contracts/toolContracts.ts:48-94]()
- [tests/boundary/mcp/toolSchemaValidity.test.ts:34-153]()
- [scripts/lib/catalog-core.mjs:1-55]()

## Capability Migration and Contract Snapshot Tests

Capability changes follow strict architecture boundaries to prevent accidental API breakage. 

### Capability Migration Rules
- **Explicit Ownership**: Maintain separation between domain analytics, contract schemas, and provider transport adapters using `buildCapabilityInventory` [src/application/CapabilityInventory.ts:7-119]().
- **Incremental Refactoring**: Validate boundary rules before generalizing common utilities.
- **Snapshot and Schema Tests**: Ensure wire schema transformations, object dependencies, and input reference handling remain consistent across targets (such as draft-07 and draft-2020-12) as tested in `toolSchemaValidity.test.ts` [tests/boundary/mcp/toolSchemaValidity.test.ts:35-64]().

Sources for section:
- [src/application/CapabilityInventory.ts:7-119]()
- [tests/boundary/mcp/toolSchemaValidity.test.ts:35-64]()

---

# Page: Application Layer

# Application Layer

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/reverse-engineer-anything/references/javascript-applications.md](.agents/skills/reverse-engineer-anything/references/javascript-applications.md)
- [src/application/AnalysisContextQueries.test.ts](src/application/AnalysisContextQueries.test.ts)
- [src/application/AnalysisContextQueries.ts](src/application/AnalysisContextQueries.ts)
- [src/application/AnalysisProvider.ts](src/application/AnalysisProvider.ts)
- [src/application/AppBundleExecutable.ts](src/application/AppBundleExecutable.ts)
- [src/application/AppBundleResourceRoot.test.ts](src/application/AppBundleResourceRoot.test.ts)
- [src/application/DirectAnalysis.ts](src/application/DirectAnalysis.ts)
- [src/application/EnhancedTools.batchCleanup.test.ts](src/application/EnhancedTools.batchCleanup.test.ts)
- [src/application/SourceLimitations.ts](src/application/SourceLimitations.ts)
- [src/application/WorkflowEvidence.test.ts](src/application/WorkflowEvidence.test.ts)
- [src/application/WorkflowEvidence.ts](src/application/WorkflowEvidence.ts)
- [src/application/analysisView/AnalysisViewService.test.ts](src/application/analysisView/AnalysisViewService.test.ts)
- [src/application/analysisView/AnalysisViewService.ts](src/application/analysisView/AnalysisViewService.ts)
- [src/application/analysisView/JavaScriptProvenanceViews.test.ts](src/application/analysisView/JavaScriptProvenanceViews.test.ts)
- [src/application/binary/AnalysisProviderEvaluation.ts](src/application/binary/AnalysisProviderEvaluation.ts)
- [src/application/binary/AnalysisProviderRegistry.test.ts](src/application/binary/AnalysisProviderRegistry.test.ts)
- [src/application/binary/AnalysisProviderRegistry.ts](src/application/binary/AnalysisProviderRegistry.ts)
- [src/application/binary/AnalysisSnapshotCache.test.ts](src/application/binary/AnalysisSnapshotCache.test.ts)
- [src/application/binary/AnalysisSnapshotCache.ts](src/application/binary/AnalysisSnapshotCache.ts)
- [src/application/binary/BinarySession.ts](src/application/binary/BinarySession.ts)
- [src/application/binary/BinarySessionBundleResources.test.ts](src/application/binary/BinarySessionBundleResources.test.ts)
- [src/application/binary/BinarySessionOpen.ts](src/application/binary/BinarySessionOpen.ts)
- [src/application/binary/BinarySessionRecords.ts](src/application/binary/BinarySessionRecords.ts)
- [src/application/binary/BinarySessionStatus.test.ts](src/application/binary/BinarySessionStatus.test.ts)
- [src/application/binary/BinarySessionStatus.ts](src/application/binary/BinarySessionStatus.ts)
- [src/application/binary/BundleResourceSession.test.ts](src/application/binary/BundleResourceSession.test.ts)
- [src/application/binary/BundleResourceSession.ts](src/application/binary/BundleResourceSession.ts)
- [src/application/binary/SessionProviderRouter.ts](src/application/binary/SessionProviderRouter.ts)
- [src/browser/CdpAuthorizedTarget.ts](src/browser/CdpAuthorizedTarget.ts)
- [src/browser/CdpBrowserProvider.ts](src/browser/CdpBrowserProvider.ts)
- [src/browser/CdpDiscoveryTargets.test.ts](src/browser/CdpDiscoveryTargets.test.ts)
- [src/browser/CdpDiscoveryTargets.ts](src/browser/CdpDiscoveryTargets.ts)
- [src/browser/CdpElectronProvider.ts](src/browser/CdpElectronProvider.ts)
- [src/browser/CdpEndpoint.test.ts](src/browser/CdpEndpoint.test.ts)
- [src/browser/CdpEndpoint.ts](src/browser/CdpEndpoint.ts)
- [src/browser/CdpTargetSession.ts](src/browser/CdpTargetSession.ts)
- [src/browser/PlaywrightScenarioServiceWorkers.test.ts](src/browser/PlaywrightScenarioServiceWorkers.test.ts)
- [src/contracts/analysisViewToolContracts.ts](src/contracts/analysisViewToolContracts.ts)
- [src/contracts/toolOutputSchemaPrimitives.ts](src/contracts/toolOutputSchemaPrimitives.ts)
- [src/domain/analysisView/analysisView.test.ts](src/domain/analysisView/analysisView.test.ts)
- [src/domain/analysisView/analysisView.ts](src/domain/analysisView/analysisView.ts)
- [src/domain/analysisView/analysisViewRequest.ts](src/domain/analysisView/analysisViewRequest.ts)
- [src/domain/analysisView/analysisViewResult.ts](src/domain/analysisView/analysisViewResult.ts)
- [src/domain/analysisView/binaryLayoutView.ts](src/domain/analysisView/binaryLayoutView.ts)
- [src/domain/analysisView/javascriptApplicationView.ts](src/domain/analysisView/javascriptApplicationView.ts)
- [src/domain/analysisView/javascriptModuleReferences.ts](src/domain/analysisView/javascriptModuleReferences.ts)
- [src/domain/analysisView/nativeFunctionView.ts](src/domain/analysisView/nativeFunctionView.ts)
- [src/domain/analysisView/sourceToBundleView.ts](src/domain/analysisView/sourceToBundleView.ts)
- [src/domain/providerSelectionError.ts](src/domain/providerSelectionError.ts)
- [src/native/NativeMacOSProviderInput.test.ts](src/native/NativeMacOSProviderInput.test.ts)
- [src/native/NativeMacOSProviderMetadata.ts](src/native/NativeMacOSProviderMetadata.ts)
- [src/server/registerEnhancedTools.ts](src/server/registerEnhancedTools.ts)
- [src/server/registerOfficialTools.ts](src/server/registerOfficialTools.ts)
- [tests/acceptance/appBundleBackslashCli.test.ts](tests/acceptance/appBundleBackslashCli.test.ts)
- [tests/acceptance/applications/bundleResourceRootCliMcp.test.ts](tests/acceptance/applications/bundleResourceRootCliMcp.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.browserSocket.test.ts](tests/boundary/browser/cdpBrowserProvider.browserSocket.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.discovery_authorization.test.ts](tests/boundary/browser/cdpBrowserProvider.discovery_authorization.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.support.ts](tests/boundary/browser/cdpBrowserProvider.support.ts)
- [tests/boundary/browser/cdpCleanupCancellation.test.ts](tests/boundary/browser/cdpCleanupCancellation.test.ts)
- [tests/boundary/browser/cdpEndpointResponseBounds.test.ts](tests/boundary/browser/cdpEndpointResponseBounds.test.ts)
- [tests/boundary/cli/analysisViewCli.test.ts](tests/boundary/cli/analysisViewCli.test.ts)
- [tests/boundary/filesystem/directAnalysisSnapshotReplay.test.ts](tests/boundary/filesystem/directAnalysisSnapshotReplay.test.ts)
- [tests/boundary/mcp/addressContextBookmarks.test.ts](tests/boundary/mcp/addressContextBookmarks.test.ts)
- [tests/boundary/mcp/analysisViewMcp.test.ts](tests/boundary/mcp/analysisViewMcp.test.ts)
- [tests/boundary/mcp/enhancedTools.limitations.test.ts](tests/boundary/mcp/enhancedTools.limitations.test.ts)
- [tests/boundary/mcp/ghidraNativeApiMcp.test.ts](tests/boundary/mcp/ghidraNativeApiMcp.test.ts)
- [tests/boundary/mcp/navigationContextMcp.test.ts](tests/boundary/mcp/navigationContextMcp.test.ts)
- [tests/boundary/mcp/providerSelectionMcp.test.ts](tests/boundary/mcp/providerSelectionMcp.test.ts)
- [tests/composition/analysis-sessions/binarySession.test.ts](tests/composition/analysis-sessions/binarySession.test.ts)
- [tests/process-global/pwntoolsCliRemediation.test.ts](tests/process-global/pwntoolsCliRemediation.test.ts)

</details>



The Application Layer provides a shared runtime for the CLI and MCP adapters. It manages the lifecycle of analysis sessions, composes low-level engine operations into high-level workflows, and provides idempotent system utilities for environment diagnostics, capability inventory, artifact graph construction, and reference source imports.

Sources: [src/application/binary/BinarySession.ts:179-188](), [src/application/DirectAnalysis.ts:124-164]()

## Session Management

The core of the application layer is the `BinarySession` class (`[src/application/binary/BinarySession.ts:179-188]()`), which maintains the state of a single active analysis target across CLI and MCP adapters. Because engine dispatches work on dedicated worker threads or background processes and requires bridge teardowns to switch binaries, `BinarySession` serializes all target transitions to prevent race conditions.

### BinarySession Lifecycle
1. **Open**: Parses the `BinaryTarget`, drains any pending calls to the previous target, closes the old client bridge, and initializes a new analysis client `[src/application/binary/BinarySession.ts:31-63]()`.
2. **Execute**: Proxies tool calls to the active client. If a transition is in progress, calls wait for the transition to settle `[src/application/binary/BinarySession.ts:134-160]()`.
3. **Restore**: If a switch to a new binary fails, the session attempts to recreate the previous target's client to avoid leaving the system in a broken state `[src/application/binary/BinarySession.ts:165-188]()`.
4. **Close**: Drains calls and shuts down the active provider bridge, tracking cleanup failures using helper tracking utilities `[src/application/binary/BinarySession.ts:110-160]()`.

Binary Target Transition Flow (Code Entity Space)
```mermaid
sequenceDiagram
    participant Adapter as "src/server/createServer.ts"
    participant BinarySession as "BinarySession"
    participant SessionRouter as "SessionProviderRouter"
    participant AnalysisClientA as "AnalysisClientA"
    participant AnalysisClientB as "AnalysisClientB"

    Adapter->>BinarySession: "open(path_B)"
    BinarySession->>BinarySession: "#serialize()"
    BinarySession->>BinarySession: "#drainCalls()"
    BinarySession->>AnalysisClientA: "closeAnalysisClient()"
    destroy AnalysisClientA
    BinarySession->>SessionRouter: "resolveSessionOpen(target_B)"
    SessionRouter-->>BinarySession: "resolvedRoute"
    BinarySession->>AnalysisClientB: "createClient(target_B)"
    BinarySession->>AnalysisClientB: "execute('health')"
    AnalysisClientB-->>BinarySession: "ok"
    BinarySession-->>Adapter: "ok(target_B)"
```
Sources: [src/application/binary/BinarySession.ts:31-63](), [src/application/binary/BinarySession.ts:110-188]()

## Direct Analysis (CLI Mode)

For one-shot commands like `rea analyze <path>`, `runDirectAnalysis` manages a transient session (`[src/application/DirectAnalysis.ts:124-164]()`). Unlike the MCP server which keeps the bridge open, `DirectAnalysis` follows a strict "Open -> Execute -> Close" pattern to ensure no background processes are left running after the CLI exits. It wraps output in the `Evidence` schema, associating results with content hashes.

Sources: [src/application/DirectAnalysis.ts:116-170]()

## Analysis Snapshot Cache

The `AnalysisSnapshotCache` stores results of analysis operations to avoid redundant computations (`[src/application/binary/AnalysisSnapshotCache.ts:33-40]()`). It partitions cached data by `BinaryTarget`, `AnalysisProfileCommitment`, and `ProviderIdentity`.

Key aspects:
* **Partitioning**: Stored in nested map structures to prevent cross-target pollution.
* **Cacheability**: Determines if operations can be replayed based on parameter specificity and native source admission checks (`requiresNativeSourceAdmissionBeforeReplay`) (`[src/application/binary/AnalysisSnapshotCache.ts:156-168]()`).
* **Integrity**: Verifies that cached snapshot entries match expected execution parameters using snapshot comparison utilities (`[src/application/binary/AnalysisSnapshotCache.ts:18-34]()`).

Analysis Snapshot Cache Structure (Code Entity Space)
```mermaid
graph TD
    subgraph "src/application/binary/AnalysisSnapshotCache.ts"
        CacheRegistry["AnalysisSnapshotCache"]
    end
    subgraph "src/domain/"
        BinaryTarget["BinaryTarget"]
        AnalysisProfile["AnalysisProfileCommitment"]
        ProviderIdentity["ProviderIdentity"]
        AnalysisExecution["AnalysisExecution"]
    end

    BinaryTarget -- "targetKey" --> CacheRegistry
    AnalysisProfile -- "profileKey" --> CacheRegistry
    ProviderIdentity -- "providerKey" --> CacheRegistry
    CacheRegistry -- "stores" --> AnalysisExecution
```
Sources: [src/application/DirectAnalysis.ts:28-46](), [src/application/binary/AnalysisSnapshotCache.ts:1-50]()

## Provider Registry and Evaluation

The provider router and evaluation modules manage collections of `AnalysisProvider` instances, selecting the optimal provider via capability descriptors, profiles, and target compatibility checks (`[src/application/AnalysisProvider.ts:59-69]()`).

Provider Registry and Evaluation Flow
```mermaid
graph TD
    subgraph "src/application/"
        SessionProviderRouter["SessionProviderRouter"]
        BinarySession["BinarySession"]
    end
    subgraph "src/application/AnalysisProvider.ts"
        AnalysisProvider["AnalysisProvider"]
    end
    subgraph "src/domain/"
        BinaryTarget["BinaryTarget"]
    end

    SessionProviderRouter -- "registers" --> AnalysisProvider
    BinarySession -- "routesTo" --> BinaryTarget
    SessionProviderRouter -- "evaluates" --> BinaryTarget
    BinarySession -- "createsClient" --> AnalysisProvider
```
Sources: [src/application/binary/BinarySession.ts:31-50](), [src/application/AnalysisProvider.ts:135-165]()

## Capability Inventory

The capability inventory subsystem builds a comprehensive enumeration of available tools and their current operational availability status (`[src/contracts/toolOutputSchemaPrimitives.ts:96-156]()`).

Key aspects:
* **Tool Contracts**: Iterates over statically defined tool definitions (e.g. `SESSION_TOOL_CONTRACTS`).
* **Provider Descriptors**: Injects provider capability metadata from the active session status.
* **Client Requirements**: Validates whether connected clients support necessary features for each tool.

Sources: [src/contracts/toolOutputSchemaPrimitives.ts:96-156]()

## Analysis Views

The analysis view subsystem projects bounded representations of completed binary-layout, JavaScript application, native function, or capture evidence without repeating analysis (`[src/application/analysisView/AnalysisViewService.ts:61-79]()`). It supports paging, collection filtering, and stable view digests through `inspectAnalysisView` and `inspectAnalysisViewValidated`.

Analysis View Processing Pipeline (Code Entity Space)
```mermaid
sequenceDiagram
    participant CLIOrMCP as "src/cli.ts / src/main.ts"
    participant ViewService as "inspectAnalysisView()"
    participant FileSource as "inspectFileView()"
    participant Validator as "inspectAnalysisViewValidated()"
    participant Projection as "prepareAnalysisViewProjection()"

    CLIOrMCP->>ViewService: "inspectAnalysisView(rawInput, lookup, options)"
    ViewService->>ViewService: "inspectAnalysisViewInputSchema.safeParse()"
    alt source.kind == 'evidence-file'
        ViewService->>FileSource: "inspectFileView()"
        FileSource->>FileSource: "readEvidenceFileSource()"
        FileSource->>Validator: "inspectAnalysisViewValidated()"
    else inline or retained
        ViewService->>Validator: "inspectAnalysisViewValidated()"
    end
    Validator->>Projection: "prepareAnalysisViewProjection(input.view)"
    Projection-->>Validator: "projectedResult"
    Validator-->>CLIOrMCP: "Result<Evidence, AnalysisError>"
```
Sources: [src/application/analysisView/AnalysisViewService.ts:61-118](), [src/domain/analysisView/analysisView.ts:34-36]()

## Artifact Inventory and Graph Construction

The artifact inventory and graph construction modules scan ZIP archives, ASAR bundles, directories, or DMG images, producing content-addressed `ArtifactNode` entries and `ArtifactEdge` relations with deterministic ordering.

Artifact Inventory Graph Flow
```mermaid
graph TD
    subgraph "src/application/"
        ArtifactReader["ArtifactReader"]
        ArtifactInventory["ArtifactInventory"]
        ArtifactGraph["ArtifactGraphConstruction"]
    end
    subgraph "src/domain/"
        ArtifactNode["ArtifactNode"]
        ArtifactEdge["ArtifactEdge"]
    end

    ArtifactReader -- "yieldsEntries" --> ArtifactInventory
    ArtifactInventory -- "hashesContent" --> ArtifactNode
    ArtifactInventory -- "constructsEdges" --> ArtifactEdge
    ArtifactGraph -- "materializes" --> ArtifactNode
```
Sources: [src/domain/analysisView/analysisView.ts:164-166]()

## Reference Source Import

The reference source import subsystem parses directories of source code into historical graphs, applying security exclusion policies, parsing file entries, extracting relationships via `parseReferenceSourceImports`, and computing content hashes (`[src/domain/referenceSourceImportParsing.ts:65-69]`, `[src/application/ReferenceSourceImportEntries.ts:124-131]()`).

Reference Source Import Flow
```mermaid
graph TD
    subgraph "ReferenceSourceModule"
        importReferenceSource["importReferenceSource"]
        prepareReferenceSourceImport["prepareReferenceSourceImport"]
        readReferenceSource["readReferenceSource"]
        createHistoricalSourceGraph["historicalSourceGraphSchema"]
    end
    subgraph "src/domain/"
        PreparedPolicy["PreparedPolicy"]
        ReadResult["ReadResult"]
        HistoricalSourceGraph["HistoricalSourceGraph"]
    end

    importReferenceSource -- "configures" --> prepareReferenceSourceImport
    prepareReferenceSourceImport -- "outputs" --> PreparedPolicy
    importReferenceSource -- "calls" --> readReferenceSource
    readReferenceSource -- "outputs" --> ReadResult
    ReadResult -- "buildsGraph" --> createHistoricalSourceGraph
```
Sources: [src/domain/referenceSourceImportParsing.ts:65-69](), [src/application/ReferenceSourceImportEntries.ts:124-131]()

---

# Page: Server Layer (MCP Adapter)

# Server Layer (MCP Adapter)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/reverse-engineer-anything/SKILL.md](.agents/skills/reverse-engineer-anything/SKILL.md)
- [.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md](.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/index.md](docs/index.md)
- [scripts/lib/catalog-builders.mjs](scripts/lib/catalog-builders.mjs)
- [scripts/lib/catalog-core.mjs](scripts/lib/catalog-core.mjs)
- [scripts/lib/mcp-startup-probe.d.mts](scripts/lib/mcp-startup-probe.d.mts)
- [scripts/lib/mcp-startup-probe.mjs](scripts/lib/mcp-startup-probe.mjs)
- [scripts/verify-package-mcp.mjs](scripts/verify-package-mcp.mjs)
- [scripts/verify-package-prompts.mjs](scripts/verify-package-prompts.mjs)
- [src/application/CapabilityInventory.test.ts](src/application/CapabilityInventory.test.ts)
- [src/application/CapabilityInventory.ts](src/application/CapabilityInventory.ts)
- [src/application/analysisView/evidenceFileSource.test.ts](src/application/analysisView/evidenceFileSource.test.ts)
- [src/application/analysisView/evidenceFileSource.ts](src/application/analysisView/evidenceFileSource.ts)
- [src/application/binary/BinarySessionPort.ts](src/application/binary/BinarySessionPort.ts)
- [src/catalogIdentity.ts](src/catalogIdentity.ts)
- [src/cliCommandNames.ts](src/cliCommandNames.ts)
- [src/config/mcpResponseBudget.ts](src/config/mcpResponseBudget.ts)
- [src/config/mcpStartupBudgets.test.ts](src/config/mcpStartupBudgets.test.ts)
- [src/config/mcpStartupBudgets.ts](src/config/mcpStartupBudgets.ts)
- [src/config/positiveDecimalInteger.ts](src/config/positiveDecimalInteger.ts)
- [src/contracts/toolContracts.ts](src/contracts/toolContracts.ts)
- [src/contracts/toolEffects.test.ts](src/contracts/toolEffects.test.ts)
- [src/contracts/toolEffects.ts](src/contracts/toolEffects.ts)
- [src/domain/inputArgumentGuidance.ts](src/domain/inputArgumentGuidance.ts)
- [src/domain/inputIssueProjection.test.ts](src/domain/inputIssueProjection.test.ts)
- [src/domain/inputIssueProjection.ts](src/domain/inputIssueProjection.ts)
- [src/domain/releaseExposure.ts](src/domain/releaseExposure.ts)
- [src/ida/IdaInput.ts](src/ida/IdaInput.ts)
- [src/mcpDoctor.ts](src/mcpDoctor.ts)
- [src/mcpStartupPolicy.ts](src/mcpStartupPolicy.ts)
- [src/server/EvidenceFileDiagnosticsMcp.test.ts](src/server/EvidenceFileDiagnosticsMcp.test.ts)
- [src/server/EvidenceMcpServer.test.ts](src/server/EvidenceMcpServer.test.ts)
- [src/server/EvidenceMcpServer.ts](src/server/EvidenceMcpServer.ts)
- [src/server/EvidenceMcpServerCore.ts](src/server/EvidenceMcpServerCore.ts)
- [src/server/createServer.ts](src/server/createServer.ts)
- [src/server/mcpClientMetadata.ts](src/server/mcpClientMetadata.ts)
- [src/server/promptCompletion.ts](src/server/promptCompletion.ts)
- [src/server/registerArtifactComparisonTool.test.ts](src/server/registerArtifactComparisonTool.test.ts)
- [src/server/registerArtifactComparisonTool.ts](src/server/registerArtifactComparisonTool.ts)
- [src/server/registerFunctionComparisonTool.ts](src/server/registerFunctionComparisonTool.ts)
- [src/server/registerInvestigationTools.ts](src/server/registerInvestigationTools.ts)
- [src/server/registerNativeFunctionMatchingTool.ts](src/server/registerNativeFunctionMatchingTool.ts)
- [src/server/registerSessionStatusTool.ts](src/server/registerSessionStatusTool.ts)
- [src/server/registerSessionTools.ts](src/server/registerSessionTools.ts)
- [src/server/sessionAvailabilityPolicy.ts](src/server/sessionAvailabilityPolicy.ts)
- [src/server/toolResult.ts](src/server/toolResult.ts)
- [src/server/toolResultEncoding.test.ts](src/server/toolResultEncoding.test.ts)
- [src/server/toolResultEncoding.ts](src/server/toolResultEncoding.ts)
- [tests/acceptance/applications/javascriptModuleResolutionSemantics.test.ts](tests/acceptance/applications/javascriptModuleResolutionSemantics.test.ts)
- [tests/acceptance/applications/javascriptNativeBindingOwnership.test.ts](tests/acceptance/applications/javascriptNativeBindingOwnership.test.ts)
- [tests/acceptance/tools/historicalCaptureResources.test.ts](tests/acceptance/tools/historicalCaptureResources.test.ts)
- [tests/acceptance/tools/inspectorLifecycle.test.ts](tests/acceptance/tools/inspectorLifecycle.test.ts)
- [tests/boundary/cli/mcpDoctorHelpCli.test.ts](tests/boundary/cli/mcpDoctorHelpCli.test.ts)
- [tests/boundary/filesystem/codebuddyClientConfiguration.test.ts](tests/boundary/filesystem/codebuddyClientConfiguration.test.ts)
- [tests/boundary/filesystem/javascript-applications/javascriptModuleSpecifierPaths.test.ts](tests/boundary/filesystem/javascript-applications/javascriptModuleSpecifierPaths.test.ts)
- [tests/boundary/mcp/clientCapabilities.test.ts](tests/boundary/mcp/clientCapabilities.test.ts)
- [tests/boundary/mcp/exclusiveBoundIssuesMcp.test.ts](tests/boundary/mcp/exclusiveBoundIssuesMcp.test.ts)
- [tests/boundary/mcp/largeToolResult.test.ts](tests/boundary/mcp/largeToolResult.test.ts)
- [tests/boundary/mcp/mcpDoctor.test.ts](tests/boundary/mcp/mcpDoctor.test.ts)
- [tests/boundary/mcp/mcpStartupPolicy.test.ts](tests/boundary/mcp/mcpStartupPolicy.test.ts)
- [tests/boundary/mcp/oversizedErrorDeliveryMcp.test.ts](tests/boundary/mcp/oversizedErrorDeliveryMcp.test.ts)
- [tests/boundary/mcp/promptCompletion.test.ts](tests/boundary/mcp/promptCompletion.test.ts)
- [tests/boundary/mcp/serverIdentity.test.ts](tests/boundary/mcp/serverIdentity.test.ts)
- [tests/boundary/mcp/sessionMcp.test.ts](tests/boundary/mcp/sessionMcp.test.ts)
- [tests/boundary/mcp/toolErrorSchemaDelivery.test.ts](tests/boundary/mcp/toolErrorSchemaDelivery.test.ts)
- [tests/conformance/contracts/mcpResponseBudget.test.ts](tests/conformance/contracts/mcpResponseBudget.test.ts)
- [tests/fixtures/mcpStartupProbeChild.mjs](tests/fixtures/mcpStartupProbeChild.mjs)
- [tests/process-global/analysisViewAuthenticationFailures.test.ts](tests/process-global/analysisViewAuthenticationFailures.test.ts)
- [tests/process-global/mcpDeliveryEnvironment.test.ts](tests/process-global/mcpDeliveryEnvironment.test.ts)

</details>



The Server Layer acts as the bridge between the Model Context Protocol (MCP) and REA's application and domain logic. It is responsible for assembling the `EvidenceMcpServer` instance, registering tools spanning official proxies, enhanced workflows, session management, and specialized observation domains, and translating domain outcomes into robust MCP-compliant responses.

Sources: [src/server/createServer.ts:1-112](), [src/server/EvidenceMcpServer.ts:1-45]()

## Core Assembly: `createServer`

The `createServer` function initializes and wires the MCP server instance based on the presence of a `BinarySessionPort` or fixed-target configuration [src/server/createServer.ts:1-112]().

- **Fixed-Target Mode**: When a binary or target is supplied directly via execution arguments or environment variables, the server registers core official and enhanced toolsets against that fixed context.
- **Session Mode**: When a `BinarySessionPort` is supplied, the server registers session lifecycle tools (`open_binary`, `close_binary`, `binary_session`), enabling dynamic switching across analysis targets [src/server/createServer.ts:57-93]().
- **Optional Services & Policy**: Dynamic availability of packet capture, signal recording, WebAssembly, EVM interfaces, SQLite databases, and Frida instrumentation are evaluated against environment capabilities and injected into registration functions [src/server/createServer.ts:1-112]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpaceToCodeEntitySpace"
        ServerAssembly["ServerAssembly"] --> CreateServerFn["createServer(options: CreateServerOptions)"]
        ServerInstance["MCPServerInstance"] --> EvidenceServerClass["EvidenceMcpServer"]
        OfficialFamily["OfficialProxyTools"] --> RegisterOfficial["registerOfficialTools"]
        EnhancedFamily["EnhancedWorkflows"] --> RegisterEnhanced["registerEnhancedTools"]
        SessionFamily["SessionLifecycle"] --> RegisterSession["registerSessionTools"]
        ArtifactFamily["ArtifactInspection"] --> RegisterArtifact["registerArtifactTools"]
        ManagedFamily["ManagedCodeTools"] --> RegisterManaged["registerManagedTools"]
    end

    CreateServerFn --> EvidenceServerClass
    CreateServerFn --> RegisterOfficial
    CreateServerFn --> RegisterEnhanced
    CreateServerFn --> RegisterSession
    CreateServerFn --> RegisterArtifact
    CreateServerFn --> RegisterManaged
```
Sources: [src/server/createServer.ts:1-112](), [src/server/EvidenceMcpServer.ts:1-45]()

## Tool Registration Modules (`register*Tools`)

REA categorizes its tool catalog into granular registration modules that populate the `EvidenceMcpServer` with typed contracts defined in `TOOL_CONTRACTS` [src/contracts/toolContracts.ts:47-94]().

### 1. Official and Enhanced Tools (`registerOfficialTools`, `registerEnhancedTools`)
- **Official Tools**: Bridge directly to low-level target operations (e.g., `address_name`, `read_bytes`, `xrefs`, `set_comment`) using `OFFICIAL_TOOL_CONTRACTS` [src/contracts/toolContracts.ts:37](). Inputs are projected and outcomes are wrapped with target evidence metadata.
- **Enhanced Tools**: Register composed multi-step workflows like `analyze_function`, `binary_overview`, `batch_decompile`, and `get_call_graph` instantiated via enhanced contracts [src/contracts/toolContracts.ts:38]().

### 2. Session and Investigation Tools (`registerSessionTools`, `registerInvestigationTools`)
- **Session Tools**: Manage the target lifecycle and record investigation history, evidence bundle imports/exports, and residual unknowns [src/server/registerSessionTools.ts:1-50]().
- **Investigation Tools**: Operate over the evidence ledger to perform cross-session correlation, find changed behavior (`find_changed_behavior`), build call paths (`build_call_path`), and verify reconstructions (`verify_reconstruction`) [src/server/registerSessionTools.ts:37](), [src/server/registerInvestigationTools.ts:1-40]().

### 3. Specialized Domain Modules
- **Artifacts**: Inventory and inspect archive or compressed structures [src/server/registerArtifactTools.ts:1-20]().
- **Managed Code (.NET)**: Metadata inspection, CIL decoding, and managed application graph projection [src/server/registerManagedTools.ts:1-30](), [src/server/registerManagedWorkflowTools.ts:1-18]().
- **Electron, Web & JavaScript**: Runtime observation, CDP inspection, source location mapping, and JavaScript recovery [src/server/registerElectronTools.ts:1-30](), [src/server/registerBrowserTools.ts:1-30]().
- **Android, Firmware & Binary Diagnostics**: APK analysis, firmware region extraction, PE resource diagnostics, ELF notes, and crash analysis [src/server/registerAndroidTools.ts:1-30](), [src/server/registerFirmwareTools.ts:1-30](), [src/server/registerBinaryDiagnosticsTools.ts:1-30]().

Sources: [src/contracts/toolContracts.ts:47-94](), [src/server/registerSessionTools.ts:1-50](), [src/server/registerArtifactTools.ts:1-20](), [src/server/registerManagedTools.ts:1-30]()

## Tool Registration Options and Effects

Every tool registration applies execution hints derived from `TOOL_EFFECTS` using `toolRegistrationOptions` [src/contracts/toolEffects.ts:1-54]().

```mermaid
graph LR
    ToolEffectsData["TOOL_EFFECTS"] --> ToolRegistrationFn["toolRegistrationOptions"]
    ToolRegistrationFn --> DerivedAnnotations["DerivedToolAnnotations"]
    DerivedAnnotations --> McpServerReg["EvidenceMcpServer.registerTool"]
```
Sources: [src/contracts/toolEffects.ts:25-50](), [src/server/EvidenceMcpServer.ts:1-45]()

These annotations provide the MCP client with explicit hints regarding `readOnlyHint`, `destructiveHint`, `idempotentHint`, and `openWorldHint` based on whether operations mutate session state, launch external processes, or access the network [src/contracts/toolEffects.ts:25-30]().

Sources: [src/contracts/toolEffects.ts:25-50]()

## Tool Result Mapping (`toCallToolResult`)

The `ToolResultDelivery` class translates REA's internal `Result<JsonValue, AnalysisError>` structures into MCP `CallToolResult` objects under strict response budget constraints [src/server/toolResult.ts:1-45]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpaceToCodeEntitySpace"
        ResultSpace["DomainResultValueOrError"] --> DeliveryClass["ToolResultDelivery.toCallToolResult"]
        DeliveryClass --> OkCheck{Result.ok?}
        OkCheck -- Yes --> SuccessMapper["successResult"]
        OkCheck -- No --> ErrorMapper["toErrorToolResult"]
        SuccessMapper --> ResultEncoder["encodeToolResult"]
        ErrorMapper --> ErrorProjector["projectAnalysisError"]
    end

    subgraph "MCPWireFormat"
        ResultEncoder --> WireSuccess["CallToolResult text and structuredContent"]
        ErrorProjector --> WireError["CallToolResult isError: true"]
    end
```
Sources: [src/server/toolResult.ts:1-45](), [src/server/toolResultEncoding.ts:1-30]()

- **Success Delivery**: Formats the payload into text content while preserving the typed `structuredContent`. If results exceed the budget, actionable recovery advice or continuation pointers are returned [src/server/toolResult.ts:1-45]().
- **Error Projection**: Projects domain errors into structured error payloads via error formatting helpers, omitting sensitive stack traces while retaining diagnostic metadata.

Sources: [src/server/toolResult.ts:1-45]()

## Guided Prompts and Completion

REA exposes investigation workflows through the MCP `prompts` capability, supported by session-aware argument completers [src/server/registerPrompts.ts:1-40]().

- **Prompt Inventory**: Structured templates like `investigate_feature`, `compare_application_versions`, and `verify_reconstruction` guide agent workflows with defined objectives and steps.
- **Session-Aware Completion**: Dynamically resolves completion candidates from the live session state and evidence ledger [src/server/registerPrompts.ts:1-40]().
  - **Documents & Procedures**: Queried from the active session catalog.
  - **Evidence & Captures**: Extracted from session bundles and evidence records.
  - **Deduplication**: Results are Unicode-normalized, case-insensitive, filtered by prefix, and sorted deterministically.

Sources: [src/server/registerPrompts.ts:1-40]()

## Tool Execution Lifecycle

Every tool call dispatched by the MCP client passes through execution telemetry wrappers to record duration and status safely without logging sensitive payload data [src/server/EvidenceMcpServer.ts:1-45]().

```mermaid
sequenceDiagram
    participant McpClient as McpClient
    participant EvidenceServer as EvidenceMcpServer
    participant BinarySession as BinarySessionPort
    participant AnalysisProv as AnalysisProvider

    McpClient->>EvidenceServer: callTool(name, arguments)
    EvidenceServer->>BinarySession: session.execute(name, args)
    BinarySession->>AnalysisProv: Provider Dispatch
    AnalysisProv-->>BinarySession: Domain Result
    BinarySession-->>EvidenceServer: Result Value, Error
    EvidenceServer-->>McpClient: CallToolResult
```
Sources: [src/server/EvidenceMcpServer.ts:1-45]()

---

# Page: Tool and CLI Reference

# Tool and CLI Reference

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/CallPathTracing.ts](src/application/CallPathTracing.ts)
- [src/application/EnhancedTools.ts](src/application/EnhancedTools.ts)
- [src/cli/analysisSelector.ts](src/cli/analysisSelector.ts)
- [src/cli/coreAnalysisCommands.ts](src/cli/coreAnalysisCommands.ts)
- [src/cli/coreBinaryCommands.ts](src/cli/coreBinaryCommands.ts)
- [src/cli/coreNativeCommands.ts](src/cli/coreNativeCommands.ts)
- [src/cli/electronCommands.ts](src/cli/electronCommands.ts)
- [src/cli/javascriptApplicationAnalysis.ts](src/cli/javascriptApplicationAnalysis.ts)
- [src/cli/utilityCommands.ts](src/cli/utilityCommands.ts)
- [src/contracts/enhancedInputs.ts](src/contracts/enhancedInputs.ts)
- [src/contracts/enhancedToolContracts.ts](src/contracts/enhancedToolContracts.ts)
- [src/contracts/sessionToolContracts.ts](src/contracts/sessionToolContracts.ts)
- [src/contracts/toolOutputSchemaGroups.ts](src/contracts/toolOutputSchemaGroups.ts)
- [src/domain/analysisView/batchDecompileView.ts](src/domain/analysisView/batchDecompileView.ts)
- [src/domain/evidenceCompletionLedger.test.ts](src/domain/evidenceCompletionLedger.test.ts)
- [src/domain/native/batchDecompile.ts](src/domain/native/batchDecompile.ts)
- [src/server/ToolResultDelivery.ts](src/server/ToolResultDelivery.ts)
- [tests/boundary/cli/analysisSelectorCli.test.ts](tests/boundary/cli/analysisSelectorCli.test.ts)
- [tests/boundary/cli/analyzeAppBundlePathCli.test.ts](tests/boundary/cli/analyzeAppBundlePathCli.test.ts)
- [tests/boundary/cli/cliInputSchemaRequired.test.ts](tests/boundary/cli/cliInputSchemaRequired.test.ts)
- [tests/boundary/cli/cliJavaScriptResourceClose.test.ts](tests/boundary/cli/cliJavaScriptResourceClose.test.ts)
- [tests/boundary/cli/cliOptionAliases.test.ts](tests/boundary/cli/cliOptionAliases.test.ts)
- [tests/boundary/cli/electronCli.test.ts](tests/boundary/cli/electronCli.test.ts)
- [tests/boundary/cli/javascriptApplicationPathAdmission.test.ts](tests/boundary/cli/javascriptApplicationPathAdmission.test.ts)
- [tests/boundary/cli/referenceSourceSummary.test.ts](tests/boundary/cli/referenceSourceSummary.test.ts)
- [tests/boundary/javascript/javascriptSelectedPathEvidence.test.ts](tests/boundary/javascript/javascriptSelectedPathEvidence.test.ts)
- [tests/boundary/mcp/artifactMcp.inlineInventory.test.ts](tests/boundary/mcp/artifactMcp.inlineInventory.test.ts)
- [tests/boundary/mcp/batchDecompileViewsMcp.test.ts](tests/boundary/mcp/batchDecompileViewsMcp.test.ts)
- [tests/boundary/mcp/enhancedTools.03-returns-typed-graph-failures-and.test.ts](tests/boundary/mcp/enhancedTools.03-returns-typed-graph-failures-and.test.ts)
- [tests/boundary/mcp/enhancedTools.04-uses-complete-inventories-inline.test.ts](tests/boundary/mcp/enhancedTools.04-uses-complete-inventories-inline.test.ts)
- [tests/boundary/mcp/enhancedTools.06-rejects-incomplete-function-dossiers-at.test.ts](tests/boundary/mcp/enhancedTools.06-rejects-incomplete-function-dossiers-at.test.ts)
- [tests/boundary/mcp/enhancedTools.callPathsAndBatches.test.ts](tests/boundary/mcp/enhancedTools.callPathsAndBatches.test.ts)
- [tests/boundary/mcp/enhancedTools.inputValidation.test.ts](tests/boundary/mcp/enhancedTools.inputValidation.test.ts)
- [tests/boundary/mcp/enhancedToolsHarness.ts](tests/boundary/mcp/enhancedToolsHarness.ts)
- [tests/boundary/mcp/ghidraRoutingMcp.test.ts](tests/boundary/mcp/ghidraRoutingMcp.test.ts)
- [tests/boundary/mcp/officialTools.test.ts](tests/boundary/mcp/officialTools.test.ts)
- [tests/boundary/providers/kuna/kunaBatchDecompileMcp.test.ts](tests/boundary/providers/kuna/kunaBatchDecompileMcp.test.ts)
- [tests/composition/callPathGraphOracle.test.ts](tests/composition/callPathGraphOracle.test.ts)

</details>



REA provides a comprehensive collection of tools and CLI commands designed to analyze native binaries, managed assemblies, JavaScript and Electron applications, browsers, Android packages, and firmware [docs/cli.md:1-120](). This page provides a high-level overview of the tool and CLI command surface organized by operational family (`direct`, `enhanced`, `native`, `artifact`, `managed`, `firmware`, `android`, `browser`, `electron`, `javascript-runtime`, `application`, `session`), linking to detailed child pages where appropriate.

### Tool Architecture and Contract Mapping

All tools in REA are formally defined using a `ToolContract` inventory [src/contracts/toolContracts.ts:48-94]() that governs tool identity, effects, annotations, and input/output schema groups [src/contracts/toolContracts.ts:97-112]().

#### Diagram: Natural Language to Code Entity Bridge for Tool Execution
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["AgentIntent: \"Decompile function main\""]
    end

    subgraph "CodeEntitySpace"
        B["ToolName: \"procedure_pseudo_code\""]
        C["ToolContract: src/contracts/toolContracts.ts"]
        D["EnhancedTools: src/application/EnhancedTools.ts"]
        E["AnalysisOperationPort: src/application/AnalysisProvider.ts"]
    end

    subgraph "ProviderLayer"
        F["AnalysisExecution"]
        G["HopperProvider / GhidraProvider"]
    end

    A -- "MCP Tool Call" --> B
    B --> C
    C --> D
    D -- "executeValidated" --> E
    E -- "Provider Bridge" --> F
    F --> G
```
Sources: [src/contracts/toolContracts.ts:48-112](), [src/application/EnhancedTools.ts:119-127](), [src/server/createServer.ts:1-112]()

---

### Tool Families Overview

REA's tool capabilities are organized across twelve core operational families, mapping high-level investigation goals down to concrete domain providers and contract definitions [src/contracts/toolContracts.ts:48-94]():

1. **Direct / Official Proxy Tools**: Direct bridge tools operating on individual procedures, symbols, and memory addresses. For details, see [Official Proxy Tools](#3.1).
2. **Enhanced Workflow Tools**: Composed workflows combining multiple direct steps, such as multi-step call analysis and path tracing [src/contracts/toolContracts.ts:38-51](). For details, see [Enhanced Workflow Tools](#3.2).
3. **Native Tools**: Specialized native binary analysis commands including Mach-O inspection, Swift/ObjC metadata, and native value/UI traces [src/contracts/toolContracts.ts:18-18]().
4. **Artifact Tools**: Inspection and extraction utilities for ZIP, ASAR, DMG, and directory archive structures [src/contracts/toolContracts.ts:19-19]().
5. **Managed Tools (.NET)**: PE/CLI metadata inspection, member enumeration, CIL decoding, and managed-native boundary verification [src/contracts/toolContracts.ts:20-28]().
6. **Firmware Tools**: Binwalk and unblob integration for inspecting and extracting firmware regions [src/contracts/toolContracts.ts:21-77]().
7. **Android Tools**: APK package structure, class/method discovery, and resource decoding [src/contracts/toolContracts.ts:22-27]().
8. **Browser Tools**: CDP connection management, target sessions, page capture, and storage fingerprints [src/contracts/toolContracts.ts:29-29]().
9. **Electron Tools**: Electron app inspection, fuse reporting, and scenario hooks [src/contracts/toolContracts.ts:30-30]().
10. **JavaScript Runtime Tools**: Runtime target listing and inspection [src/contracts/toolContracts.ts:31-31]().
11. **Application Tools**: Higher-level application graphing, feature tracing, version comparison, and source-to-bundle reconciliation [src/contracts/toolContracts.ts:32-34]().
12. **Session and Evidence Tools**: Session lifecycle management (`open_binary`, `close_binary`), evidence ledgers, and comparison utilities. For details, see [Session and Evidence Tools](#3.3).

Sources: [docs/cli.md:1-160](), [src/contracts/toolContracts.ts:48-94](), [src/cliCommandNames.ts:1-157]()

---

### Official Proxy Tools

Official proxy tools serve as direct bridges to underlying static analysis providers (such as Hopper and Ghidra), exposing primitive queries like `address_name`, procedure pseudo-code and assembly extraction, listing strings, segments, xrefs, reading raw bytes, setting comments, and managing bookmarks [docs/mcp-contracts.md:14-61]().

For deep technical details, input schemas, and error projection regarding direct proxy operations, see [Official Proxy Tools](#3.1).

Sources: [docs/mcp-contracts.md:14-61](), [src/contracts/toolContracts.ts:37-51]()

---

### Enhanced Workflow Tools

Enhanced workflow tools provide higher-level compositions that chain multiple primitive queries into structured analytical outputs. These include `analyze_function`, binary overviews, batch decompilation, call graph generation, call path tracing, and native value or UI tracing [src/contracts/toolContracts.ts:38-51]().

For detailed coverage of composed workflows, budgeting, and pagination rules, see [Enhanced Workflow Tools](#3.2).

Sources: [docs/mcp-contracts.md:29-40](), [src/contracts/toolContracts.ts:38-51]()

---

### Session and Evidence Tools

Session and evidence commands manage the lifecycle of analysis sessions (`open_binary`, `close_binary`), maintain unknown registries, handle evidence ledgers, and support importing, exporting, and comparing complete evidence bundles [docs/cli.md:3-40]().

For details on session states, unknown tracking, and evidence bundle synchronization, see [Session and Evidence Tools](#3.3).

Sources: [docs/cli.md:3-40](), [src/contracts/toolContracts.ts:38-89]()

---

### CLI Command Surface and Execution Flow

The REA CLI (`scripts/rea.mjs`) serves as an independent execution path that shares application workflows and evidence contracts with the MCP server [docs/cli.md:3-6](). Commands are registered per domain (`core analysis`, `utility`, `artifact`, `managed`, `firmware`, `browser`, `electron`, `android`, `application`, `setup`, `evidence`) and process inputs through explicit CLI argument validation and result projection [src/cliCommandNames.ts:1-157]().

#### Diagram: Natural Language Space to Code Entity Space for CLI Dispatch
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A["UserCommand: \"rea search-bytes --pattern ...\""]
    end

    subgraph "CodeEntitySpace"
        B["DispatcherScript: scripts/rea.mjs"]
        C["CliCommandName: CLI_COMMANDS.searchBytes"]
        D["CommandRegistration: registerCoreNativeCommands"]
        E["DirectAnalysis: runDirectAnalysis"]
        F["ResultProjection: projectCliAnalysisResult"]
    end

    A -- "Shell Execution" --> B
    B -- "Invoke" --> C
    C --> D
    D -- "Execute" --> E
    E -- "Project Output" --> F
```
Sources: [docs/cli.md:3-120](), [src/cli/coreNativeCommands.ts:48-123](), [src/cliCommandNames.ts:1-157]()

For details on command registration across domains, JSON input conventions, and error/status projection, see [CLI Command Surface](#3.4).

Sources: [docs/cli.md:1-160](), [src/cliCommandNames.ts:1-157]()

---

# Page: Official Proxy Tools

# Official Proxy Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/ghidra/ReaGhidraBridge.java](bridge/ghidra/ReaGhidraBridge.java)
- [docs/providers/ghidra-provider.md](docs/providers/ghidra-provider.md)
- [scripts/lib/real-ghidra-boundaries.mjs](scripts/lib/real-ghidra-boundaries.mjs)
- [scripts/lib/real-ghidra-namespace-annotations.mjs](scripts/lib/real-ghidra-namespace-annotations.mjs)
- [src/application/AnalysisProvider.ts](src/application/AnalysisProvider.ts)
- [src/application/DirectAnalysis.ts](src/application/DirectAnalysis.ts)
- [src/application/SourceLimitations.ts](src/application/SourceLimitations.ts)
- [src/application/WorkflowEvidence.test.ts](src/application/WorkflowEvidence.test.ts)
- [src/application/WorkflowEvidence.ts](src/application/WorkflowEvidence.ts)
- [src/application/binary/AnalysisProviderEvaluation.ts](src/application/binary/AnalysisProviderEvaluation.ts)
- [src/application/binary/AnalysisProviderRegistry.test.ts](src/application/binary/AnalysisProviderRegistry.test.ts)
- [src/application/binary/AnalysisProviderRegistry.ts](src/application/binary/AnalysisProviderRegistry.ts)
- [src/application/binary/AnalysisSnapshotCache.test.ts](src/application/binary/AnalysisSnapshotCache.test.ts)
- [src/application/binary/AnalysisSnapshotCache.ts](src/application/binary/AnalysisSnapshotCache.ts)
- [src/application/binary/BinarySession.ts](src/application/binary/BinarySession.ts)
- [src/application/binary/BinarySessionOpen.ts](src/application/binary/BinarySessionOpen.ts)
- [src/application/binary/BinarySessionRecords.ts](src/application/binary/BinarySessionRecords.ts)
- [src/application/binary/BinarySessionStatus.test.ts](src/application/binary/BinarySessionStatus.test.ts)
- [src/application/binary/BinarySessionStatus.ts](src/application/binary/BinarySessionStatus.ts)
- [src/application/binary/SessionProviderRouter.ts](src/application/binary/SessionProviderRouter.ts)
- [src/contracts/officialToolContracts.ts](src/contracts/officialToolContracts.ts)
- [src/contracts/toolOutputSchemaPrimitives.ts](src/contracts/toolOutputSchemaPrimitives.ts)
- [src/domain/providerSelectionError.ts](src/domain/providerSelectionError.ts)
- [src/ghidra/GhidraAnalysisProfile.ts](src/ghidra/GhidraAnalysisProfile.ts)
- [src/ghidra/GhidraClient.ts](src/ghidra/GhidraClient.ts)
- [src/ghidra/GhidraClientTypes.ts](src/ghidra/GhidraClientTypes.ts)
- [src/ghidra/GhidraDiagnostics.test.ts](src/ghidra/GhidraDiagnostics.test.ts)
- [src/ghidra/GhidraDiagnostics.ts](src/ghidra/GhidraDiagnostics.ts)
- [src/ghidra/GhidraFunctionValues.test.ts](src/ghidra/GhidraFunctionValues.test.ts)
- [src/ghidra/GhidraFunctionValues.ts](src/ghidra/GhidraFunctionValues.ts)
- [src/ghidra/GhidraInventoryValues.test.ts](src/ghidra/GhidraInventoryValues.test.ts)
- [src/ghidra/GhidraInventoryValues.ts](src/ghidra/GhidraInventoryValues.ts)
- [src/ghidra/GhidraProvider.behavior.test.ts](src/ghidra/GhidraProvider.behavior.test.ts)
- [src/ghidra/GhidraProvider.ts](src/ghidra/GhidraProvider.ts)
- [src/ghidra/GhidraProviderCapabilities.ts](src/ghidra/GhidraProviderCapabilities.ts)
- [src/ghidra/GhidraProviderClient.ts](src/ghidra/GhidraProviderClient.ts)
- [src/ghidra/GhidraRawProfileDigest.test.ts](src/ghidra/GhidraRawProfileDigest.test.ts)
- [src/ghidra/GhidraSnapshotCache.test.ts](src/ghidra/GhidraSnapshotCache.test.ts)
- [src/native/NativeMacOSProviderInput.test.ts](src/native/NativeMacOSProviderInput.test.ts)
- [src/native/NativeMacOSProviderMetadata.ts](src/native/NativeMacOSProviderMetadata.ts)
- [src/process/ProviderProcess.ts](src/process/ProviderProcess.ts)
- [src/process/ProviderProcessOutput.test.ts](src/process/ProviderProcessOutput.test.ts)
- [src/server/registerEnhancedTools.ts](src/server/registerEnhancedTools.ts)
- [src/server/registerOfficialTools.ts](src/server/registerOfficialTools.ts)
- [tests/boundary/filesystem/directAnalysisSnapshotReplay.test.ts](tests/boundary/filesystem/directAnalysisSnapshotReplay.test.ts)
- [tests/boundary/mcp/enhancedTools.limitations.test.ts](tests/boundary/mcp/enhancedTools.limitations.test.ts)
- [tests/boundary/mcp/ghidraEvidenceMcp.test.ts](tests/boundary/mcp/ghidraEvidenceMcp.test.ts)
- [tests/boundary/mcp/ghidraInventoryMcp.test.ts](tests/boundary/mcp/ghidraInventoryMcp.test.ts)
- [tests/boundary/mcp/ghidraMcpHarness.ts](tests/boundary/mcp/ghidraMcpHarness.ts)
- [tests/boundary/mcp/ghidraNativeApiMcp.test.ts](tests/boundary/mcp/ghidraNativeApiMcp.test.ts)
- [tests/boundary/mcp/providerSelectionMcp.test.ts](tests/boundary/mcp/providerSelectionMcp.test.ts)
- [tests/boundary/providers/ghidra/ghidraClient.fixture.ts](tests/boundary/providers/ghidra/ghidraClient.fixture.ts)
- [tests/boundary/providers/ghidra/ghidraClient.test.ts](tests/boundary/providers/ghidra/ghidraClient.test.ts)
- [tests/composition/analysis-sessions/binarySession.test.ts](tests/composition/analysis-sessions/binarySession.test.ts)
- [tests/conformance/ghidra/namespaces.c](tests/conformance/ghidra/namespaces.c)
- [tests/fixtures/fakeGhidra.mjs](tests/fixtures/fakeGhidra.mjs)
- [tests/process-global/pwntoolsCliRemediation.test.ts](tests/process-global/pwntoolsCliRemediation.test.ts)

</details>



## Purpose and Scope
The **Official Proxy Tools** provide a direct, low-latency bridge to underlying native analysis backends such as Hopper and Ghidra. Unlike enhanced workflow tools that compose multiple operations, official proxy tools map 1:1 to the provider's internal analysis primitives. This page details their inventory, schema definitions, registration pipeline, execution data flow, and evidence generation. Covered capabilities include address resolution (`address_name`), procedure disassembly and pseudocode (`procedure_pseudo_code`, `procedure_assembly`), structural inventories (`list_procedures`, `list_strings`, `list_names`, `list_segments`), searches, cross-references (`xrefs`), memory reads (`read_bytes`), metadata modifications (`set_comment`), and bookmark management.

Sources: [src/contracts/officialToolContracts.ts:30-51](), [src/server/registerOfficialTools.ts:1-12]()

---

## Architecture and Data Flow

Official tools are registered dynamically via `registerOfficialTools` [src/server/registerOfficialTools.ts:1-12](), which iterates over `OFFICIAL_TOOL_CONTRACTS` [src/contracts/officialToolContracts.ts:54-124](). When an MCP client invokes a tool, the request passes through Zod strict input validation (`contract.inputSchema.parse`), is admitted by session access controls, and executes against the active binary session via `runOfficialOperation` [src/server/registerOfficialTools.ts:1-12](). Successful results are automatically wrapped in an `Evidence` envelope via `createEvidence` [src/domain/evidence.ts:1-20]() and registered with the investigation ledger before delivery.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["LLM_Prompt_Decompile_Procedure_At_0x1000"]
    end

    subgraph "Code Entity Space"
        B["OFFICIAL_TOOL_CONTRACTS"]
        C["registerOfficialTools"]
        D["runOfficialOperation"]
        E["AnalysisOperationPort"]
        F["GhidraClient"]
    end

    A -->|"callTool('procedure_pseudo_code')"| B
    B --> C
    C --> D
    D --> E
    E --> F
```
Title: Official Tool Execution Data Flow
Sources: [src/contracts/officialToolContracts.ts:30-51](), [src/server/registerOfficialTools.ts:1-12]()

---

## Tool Categories and Implementation

The official proxy tool suite is defined in `OFFICIAL_TOOL_CONTRACTS` [src/contracts/officialToolContracts.ts:54-124](). They enforce strict input schemas and tie directly into output schema groups.

### 1. Navigation and State Tools
These tools manage interactive or session-bound cursor states and document enumeration.

| Tool Name | Purpose | Implementation Detail |
| :--- | :--- | :--- |
| `current_address` | Returns the provider's current cursor address for UI-backed sessions. | [src/contracts/officialToolContracts.ts:92-95]() |
| `goto_address` | Moves the provider's GUI cursor to a mapped address. | [src/contracts/officialToolContracts.ts:106-110]() |
| `current_document` | Returns the document currently selected by the provider bridge. | [src/contracts/officialToolContracts.ts:102-105]() |
| `list_documents` | Enumerates provider program or document identities. | [src/contracts/officialToolContracts.ts:122-124]() |

Sources: [src/contracts/officialToolContracts.ts:92-124]()

### 2. Analysis Discovery and Inventories
Discovery tools extract structural metadata (names, procedures, strings, and memory segments) from the binary database.

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL["LLM_Prompt_List_Procedures_And_Segments"]
    end

    subgraph "Code Entity Space"
        TC["OFFICIAL_TOOL_CONTRACTS"]
        LP["list_procedures"]
        LS["list_segments"]
        LN["list_names"]
        BR["ReaGhidraBridge.java"]
    end

    NL -->|"Request inventory"| TC
    TC --> LP
    TC --> LS
    TC --> LN
    LP --> BR
    LS --> BR
    LN --> BR
```
Title: Discovery and Inventory Resolution Bridge
Sources: [src/contracts/officialToolContracts.ts:54-124](), [bridge/ghidra/ReaGhidraBridge.java:143-176]()

### 3. Procedure and Symbol Analysis
These extract low-level disassembly, decompiled pseudocode, basic block boundaries, and incoming/outgoing references.

*   `procedure_pseudo_code`: Retrieves C-like decompiled representations for a specified function or address [src/contracts/officialToolContracts.ts:30-51]().
*   `procedure_assembly`: Retrieves ordered instruction disassembly arrays.
*   `xrefs`: Queries incoming and outgoing cross-reference paths for a target address.
*   `address_name`: Resolves the primary analyzed symbol name at code or data addresses [src/contracts/officialToolContracts.ts:82-85]().

Sources: [src/contracts/officialToolContracts.ts:30-85]()

### 4. Mutation and Annotation Tools
Destructive or state-updating operations modify the ephemeral or persistent analysis database.

*   `annotate_native_function`: Atomically updates function names and/or entry comments, rolling back on validation failure [src/contracts/officialToolContracts.ts:55-59]().
*   `comment`: Reads regular analysis comments at an address [src/contracts/officialToolContracts.ts:87-90]().
*   `list_bookmarks`: Enumerates bookmarks as address-name pairs [src/contracts/officialToolContracts.ts:117-120]().

Sources: [src/contracts/officialToolContracts.ts:55-120]()

---

## Evidence Wrapping and Result Delivery

When an official tool executes successfully, the resulting value is packaged into an immutable `Evidence` record linking the output to the exact SHA-256 binary hash and analysis parameters.

```mermaid
graph TD
    subgraph "Natural Language Space"
        P["LLM_Request_Execute_Bridge_Tool"]
    end

    subgraph "Code Entity Space"
        EO["runOfficialOperation"]
        CE["createEvidence"]
        RE["EvidenceLedger"]
        DT["toEvidenceToolResult"]
    end

    P --> EO
    EO -->|"Result ok"| CE
    CE -->|"Produce Evidence"| RE
    RE --> DT
    DT -->|"MCP Wire Format"| P
```
Title: Evidence Generation Pipeline
Sources: [src/server/registerOfficialTools.ts:1-12](), [src/domain/evidence.ts:1-20]()

---

## Schema and Input Validation

All official tools use strict Zod schemas defined via `OFFICIAL_TOOL_CONTRACTS`. Optional parameters like `document` or `address` are coerced or validated against helper definitions (`toolContractHelpers.ts`). Oversized responses or failure states are processed through `toolResult` [src/server/registerOfficialTools.ts:1-12]() to guarantee that result payloads remain within MCP transport buffer constraints.

Sources: [src/contracts/officialToolContracts.ts:1-51](), [src/server/registerOfficialTools.ts:1-12]()

---

# Page: Enhanced Workflow Tools

# Enhanced Workflow Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/AnalysisEvidenceSources.ts](src/application/AnalysisEvidenceSources.ts)
- [src/application/CallPathTracing.ts](src/application/CallPathTracing.ts)
- [src/application/CallRelationshipTraversal.ts](src/application/CallRelationshipTraversal.ts)
- [src/application/EnhancedLiteralTracing.ts](src/application/EnhancedLiteralTracing.ts)
- [src/application/EnhancedToolTypes.ts](src/application/EnhancedToolTypes.ts)
- [src/application/EnhancedTools.objcClasses.test.ts](src/application/EnhancedTools.objcClasses.test.ts)
- [src/application/EnhancedTools.ts](src/application/EnhancedTools.ts)
- [src/application/WorkflowAnalysisProfile.ts](src/application/WorkflowAnalysisProfile.ts)
- [src/application/native/EnhancedNativeInvestigation.test.ts](src/application/native/EnhancedNativeInvestigation.test.ts)
- [src/application/native/NativeCallRoutes.test.ts](src/application/native/NativeCallRoutes.test.ts)
- [src/application/native/NativeCallRoutes.ts](src/application/native/NativeCallRoutes.ts)
- [src/application/native/NativeDispatchMetadataInspection.ts](src/application/native/NativeDispatchMetadataInspection.ts)
- [src/application/native/NativeUiActionTrace.ts](src/application/native/NativeUiActionTrace.ts)
- [src/application/native/NativeValueTrace.fixture.ts](src/application/native/NativeValueTrace.fixture.ts)
- [src/application/native/NativeValueTrace.test.ts](src/application/native/NativeValueTrace.test.ts)
- [src/application/native/NativeValueTrace.ts](src/application/native/NativeValueTrace.ts)
- [src/application/native/NativeValueTraceBindings.ts](src/application/native/NativeValueTraceBindings.ts)
- [src/application/native/NativeValueTraceBudget.ts](src/application/native/NativeValueTraceBudget.ts)
- [src/application/native/NativeValueTraceStops.test.ts](src/application/native/NativeValueTraceStops.test.ts)
- [src/cli/projectCliAnalysisResult.ts](src/cli/projectCliAnalysisResult.ts)
- [src/contracts/enhancedInputs.ts](src/contracts/enhancedInputs.ts)
- [src/contracts/enhancedToolContracts.ts](src/contracts/enhancedToolContracts.ts)
- [src/contracts/sessionToolContracts.ts](src/contracts/sessionToolContracts.ts)
- [src/contracts/toolOutputSchemaGroups.ts](src/contracts/toolOutputSchemaGroups.ts)
- [src/domain/analysisView/batchDecompileView.ts](src/domain/analysisView/batchDecompileView.ts)
- [src/domain/native/batchDecompile.ts](src/domain/native/batchDecompile.ts)
- [src/domain/native/literalFeatureTrace.ts](src/domain/native/literalFeatureTrace.ts)
- [src/domain/native/nativeInvestigationGraph.test.ts](src/domain/native/nativeInvestigationGraph.test.ts)
- [src/domain/native/nativeInvestigationGraph.ts](src/domain/native/nativeInvestigationGraph.ts)
- [src/domain/native/nativeValueTrace.ts](src/domain/native/nativeValueTrace.ts)
- [src/domain/native/objcSwiftMetadata.test.ts](src/domain/native/objcSwiftMetadata.test.ts)
- [src/domain/native/objcSwiftMetadata.ts](src/domain/native/objcSwiftMetadata.ts)
- [src/domain/objcClassSymbol.ts](src/domain/objcClassSymbol.ts)
- [src/domain/swiftSymbolClassification.ts](src/domain/swiftSymbolClassification.ts)
- [src/domain/symbolAnalysis.objcClasses.test.ts](src/domain/symbolAnalysis.objcClasses.test.ts)
- [src/domain/symbolAnalysis.test.ts](src/domain/symbolAnalysis.test.ts)
- [src/domain/symbolAnalysis.ts](src/domain/symbolAnalysis.ts)
- [src/server/ToolResultDelivery.ts](src/server/ToolResultDelivery.ts)
- [tests/acceptance/keyedArchiveInputFields.test.ts](tests/acceptance/keyedArchiveInputFields.test.ts)
- [tests/boundary/cli/projectCliAnalysisResult.test.ts](tests/boundary/cli/projectCliAnalysisResult.test.ts)
- [tests/boundary/cli/traceNativeValuesCompletenessCli.test.ts](tests/boundary/cli/traceNativeValuesCompletenessCli.test.ts)
- [tests/boundary/filesystem/undeliveredSourceClosure.test.ts](tests/boundary/filesystem/undeliveredSourceClosure.test.ts)
- [tests/boundary/mcp/artifactMcp.inlineInventory.test.ts](tests/boundary/mcp/artifactMcp.inlineInventory.test.ts)
- [tests/boundary/mcp/batchDecompileViewsMcp.test.ts](tests/boundary/mcp/batchDecompileViewsMcp.test.ts)
- [tests/boundary/mcp/enhancedTools.01-lists-the-complete-target-open.test.ts](tests/boundary/mcp/enhancedTools.01-lists-the-complete-target-open.test.ts)
- [tests/boundary/mcp/enhancedTools.03-returns-typed-graph-failures-and.test.ts](tests/boundary/mcp/enhancedTools.03-returns-typed-graph-failures-and.test.ts)
- [tests/boundary/mcp/enhancedTools.04-uses-complete-inventories-inline.test.ts](tests/boundary/mcp/enhancedTools.04-uses-complete-inventories-inline.test.ts)
- [tests/boundary/mcp/enhancedTools.06-rejects-incomplete-function-dossiers-at.test.ts](tests/boundary/mcp/enhancedTools.06-rejects-incomplete-function-dossiers-at.test.ts)
- [tests/boundary/mcp/enhancedTools.callPathsAndBatches.test.ts](tests/boundary/mcp/enhancedTools.callPathsAndBatches.test.ts)
- [tests/boundary/mcp/enhancedTools.inputValidation.test.ts](tests/boundary/mcp/enhancedTools.inputValidation.test.ts)
- [tests/boundary/mcp/enhancedTools.swiftTypes.test.ts](tests/boundary/mcp/enhancedTools.swiftTypes.test.ts)
- [tests/boundary/mcp/enhancedTools.traceFeatureCoverage.test.ts](tests/boundary/mcp/enhancedTools.traceFeatureCoverage.test.ts)
- [tests/boundary/mcp/enhancedToolsHarness.ts](tests/boundary/mcp/enhancedToolsHarness.ts)
- [tests/boundary/mcp/ghidraRoutingMcp.test.ts](tests/boundary/mcp/ghidraRoutingMcp.test.ts)
- [tests/boundary/mcp/nativeDispatchAvailability.test.ts](tests/boundary/mcp/nativeDispatchAvailability.test.ts)
- [tests/boundary/mcp/nativeUiAvailability.test.ts](tests/boundary/mcp/nativeUiAvailability.test.ts)
- [tests/boundary/mcp/nativeUiPartialCallRoutesMcp.test.ts](tests/boundary/mcp/nativeUiPartialCallRoutesMcp.test.ts)
- [tests/boundary/mcp/nativeValueTraceCleanupIncomplete.test.ts](tests/boundary/mcp/nativeValueTraceCleanupIncomplete.test.ts)
- [tests/boundary/mcp/nativeValueTraceCompleteness.test.ts](tests/boundary/mcp/nativeValueTraceCompleteness.test.ts)
- [tests/boundary/mcp/nativeValueTraceFailures.test.ts](tests/boundary/mcp/nativeValueTraceFailures.test.ts)
- [tests/boundary/mcp/officialTools.test.ts](tests/boundary/mcp/officialTools.test.ts)
- [tests/boundary/providers/kuna/kunaBatchDecompileMcp.test.ts](tests/boundary/providers/kuna/kunaBatchDecompileMcp.test.ts)
- [tests/composition/callPathGraphOracle.test.ts](tests/composition/callPathGraphOracle.test.ts)
- [tests/process-global/oneShotSourceClosure.test.ts](tests/process-global/oneShotSourceClosure.test.ts)

</details>



The purpose of the **Enhanced Workflow Tools** layer in REA is to provide high-level, composed workflows that aggregate multiple low-level provider operations into a single logical analysis action [src/application/EnhancedTools.ts:111-117](). Unlike official proxy tools that map 1:1 to a provider's primitives, enhanced tools handle complex, multi-step reverse-engineering routines such as recursive call-graph traversal, pattern-based symbol analysis for Swift and Objective-C [src/application/EnhancedTools.ts:138-160](), native value flow tracking [src/application/native/NativeValueTrace.ts:40-44](), UI-to-code investigation [src/application/native/NativeUiActionTrace.ts:38-42](), and robust resource budgeting.

---

## Architecture and Composition Logic

Enhanced workflows are centralized in the `EnhancedTools` class located in `src/application/EnhancedTools.ts` [src/application/EnhancedTools.ts:119-122](). They accept an `AnalysisOperationPort` [src/application/EnhancedTools.ts:120-120]() interface to dispatch primitive operations across analysis providers.

To ensure performance and input safety, callers use `execute` for untrusted inputs which are parsed once via Zod schemas, or `executeValidated` when the input boundary has already validated the payload [src/application/EnhancedTools.ts:123-127]().

### Natural Language Space to Code Entity Space: Workflow Orchestration

The following diagram bridges analyst intents (Natural Language Space) to specific application classes, methods, and provider operations (Code Entity Space).

**Workflow Tool Dispatch Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        REQ_SWIFT["\"Show me Swift classes matching Auth\""]
        REQ_VALS["\"Trace native values for procedure 0x1000\""]
        REQ_UI["\"Trace UI action buildTapped: to code\""]
    end

    subgraph "Application_Layer_src_application"
        DISPATCH["EnhancedTools.execute()"]
        SWIFT_EXEC["EnhancedTools.executeValidated(get_objc_classes)"]
        VAL_TRACE["traceNativeValues()"]
        UI_TRACE["traceNativeUiAction()"]
    end

    subgraph "Code_Entity_Space_Provider_Domain"
        LIST_PROC["AnalysisOperationPort.execute(list_procedures)"]
        CAT_SWIFT["categorizeSwiftTypes()"]
        ANALYZE_FUNC["AnalysisOperationPort.execute(analyze_function)"]
        DECODE_UI["AnalysisOperationPort.execute(decode_interface_builder)"]
    end

    REQ_SWIFT --> DISPATCH
    REQ_VALS --> DISPATCH
    REQ_UI --> DISPATCH

    DISPATCH --> SWIFT_EXEC
    DISPATCH --> VAL_TRACE
    DISPATCH --> UI_TRACE

    SWIFT_EXEC --> LIST_PROC
    LIST_PROC --> CAT_SWIFT

    VAL_TRACE --> ANALYZE_FUNC
    UI_TRACE --> DECODE_UI
```
Sources: [src/application/EnhancedTools.ts:123-178](), [src/application/native/NativeValueTrace.ts:40-44](), [src/application/native/NativeUiActionTrace.ts:38-42](), [src/domain/symbolAnalysis.ts:26-41]()

---

## Core Composed Workflows

### 1. `analyze_function`
*   **Purpose:** Fetches a comprehensive function dossier combining disassembly, metadata, basic blocks, and native value or API flows [src/application/EnhancedTools.ts:143-144]().
*   **Implementation:** Dispatches directly to the underlying provider via `AnalysisOperationPort` and parses the output through function dossier validation schemas.
Sources: [src/application/EnhancedTools.ts:143-144](), [src/domain/native/functionDossier.ts:31-33]()

### 2. `binary_overview`
*   **Purpose:** Aggregates segment layouts, procedure counts, symbol inventories, and string summaries into a unified binary perspective [src/contracts/enhancedToolContracts.ts:78-81]().
*   **Implementation:** Executes parallel or sequential probes for segment lists, procedure inventories, named symbols, and strings [tests/boundary/mcp/enhancedTools.01-lists-the-complete-target-open.test.ts:77-201]().
Sources: [src/contracts/enhancedToolContracts.ts:78-81](), [tests/boundary/mcp/enhancedTools.01-lists-the-complete-target-open.test.ts:77-201]()

### 3. `batch_decompile`
*   **Purpose:** Decompiles multiple target addresses concurrently or sequentially in input order, preserving each input selector and reporting canonical entry points and aggregate counts [src/contracts/enhancedToolContracts.ts:49-54]().
*   **Implementation:** Maps an array of addresses to procedure pseudo-code requests via `enhancedInputSchemas.batch_decompile`, isolating individual failures without crashing the entire batch [src/application/EnhancedTools.ts:167-172]().
Sources: [src/application/EnhancedTools.ts:167-172](), [src/contracts/enhancedToolContracts.ts:49-54]()

### 4. `get_call_graph`
*   **Purpose:** Resolves symbols or addresses to canonical procedure entries, then traverses the bound provider's caller or callee relationships until the reachable graph is exhausted [src/contracts/enhancedToolContracts.ts:61-66]().
*   **Implementation:** Maintains a traversal queue with visited address tracking and typed relationship coverage structures [src/application/CallRelationshipTraversal.ts:10-13]().
Sources: [src/application/EnhancedTools.ts:173-178](), [src/contracts/enhancedToolContracts.ts:61-66](), [src/application/CallRelationshipTraversal.ts:10-13]()

### 5. `trace_call_path`
*   **Purpose:** Reconstructs call paths between a `start` address and a `goal` address by traversing directed call edges [src/application/CallPathTracing.ts:30-34]().
*   **Implementation:** Delegates to `traceCallPath` using recorded function snapshots, checking path reachability and residual unknowns [src/application/CallPathTracing.ts:79-84]().
Sources: [src/application/CallPathTracing.ts:30-34](), [src/application/CallPathTracing.ts:79-84]()

---

## Swift and Objective-C Class Analysis

*   **`analyze_swift_types`**: Categorizes analyzed Swift procedure names using their manglings or same-address symbol aliases via `categorizeSwiftTypes`, decoding nominal contexts into classes, structs, enums, protocols, and extensions [src/domain/symbolAnalysis.ts:77-88]().
*   **`get_objc_classes` / `get_objc_protocols`**: Discover Objective-C and Swift protocol labels and class candidate selectors, coalescing exact proven import identities via `projectObjcClassCandidates` and `discoverObjcProtocols` [src/domain/symbolAnalysis.ts:26-74]().
Sources: [src/domain/symbolAnalysis.ts:26-88]()

---

## Native Value and UI Action Traces

*   **`trace_native_values`**: Composes bounded high-level p-code def-use graphs across resolved call boundaries using `traceNativeValues` [src/application/native/NativeValueTrace.ts:40-44]() and value trace budgeting (`createValueTraceBudget`) [src/application/native/NativeValueTrace.ts:29-30]().
*   **`trace_native_ui_action`**: Correlates compiled Interface Builder archives (NIB/Storyboard) with native Objective-C/Swift dispatch metadata using `traceNativeUiAction` to map UI actions to native handlers [src/application/native/NativeUiActionTrace.ts:38-42]().

### Natural Language Space to Code Entity Space: Advanced Tracing

**UI and Value Trace Dispatch Flow**
```mermaid
graph TD
    subgraph "Natural_Language_Space"
        REQ_UI_TRACE["\"Connect UI button press to disassembly\""]
        REQ_VAL_TRACE["\"Trace variable definitions across calls\""]
    end

    subgraph "Application_Layer"
        UI_ACTION_FN["traceNativeUiAction()"]
        VAL_TRACE_FN["traceNativeValues()"]
    end

    subgraph "Code_Entity_Space"
        DECODE_IB["AnalysisOperationPort.execute(decode_interface_builder)"]
        INSPECT_DISPATCH["inspectNativeDispatch()"]
        JOIN_GRAPH["joinInterfaceBuilderDispatch()"]
        ANALYZE_FN["AnalysisOperationPort.execute(analyze_function)"]
    end

    REQ_UI_TRACE --> UI_ACTION_FN
    REQ_VAL_TRACE --> VAL_TRACE_FN

    UI_ACTION_FN --> DECODE_IB
    UI_ACTION_FN --> INSPECT_DISPATCH
    DECODE_IB --> JOIN_GRAPH
    INSPECT_DISPATCH --> JOIN_GRAPH

    VAL_TRACE_FN --> ANALYZE_FN
```
Sources: [src/application/native/NativeUiActionTrace.ts:38-54](), [src/application/native/NativeValueTrace.ts:40-44]()

---

## Resource Budgeting, Pagination, and Evidence Management

Enhanced workflow tools enforce strict resource budgets and produce verifiable `Evidence` records to guarantee safety and determinism during large-scale binary analysis.

| Workflow Tool | Budget Parameter | Bounding Mechanism | Evidence Retention |
| :--- | :--- | :--- | :--- |
| `trace_native_values` | `max_functions`, `max_nodes`, `max_edges` | `createValueTraceBudget` halts expansion upon limit exhaustion [src/application/native/NativeValueTrace.ts:63-65]() | Retains per-procedure evidence IDs and target digests [src/application/native/NativeValueTrace.ts:163-171]() |
| `trace_native_ui_action` | `max_nodes`, `max_edges`, `max_documents` | Bounded graph truncation with explicit coverage status [src/application/native/NativeUiActionTrace.ts:47-51]() | Links interface builder archives to native dispatch records [src/application/native/NativeUiActionTrace.ts:116-138]() |
| `batch_decompile` / `decompile_all` | Per-function limits, resume tokens | Explicit failure isolation per item without aborting batch [src/contracts/enhancedToolContracts.ts:49-59]() | Output manifests with error counts and index references [src/contracts/enhancedToolContracts.ts:49-59]() |

Sources: [src/application/native/NativeValueTrace.ts:63-171](), [src/application/native/NativeUiActionTrace.ts:47-138](), [src/contracts/enhancedToolContracts.ts:49-59]()

---

# Page: Session and Evidence Tools

# Session and Evidence Tools

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/agent-environments/state-writes/spec.md](docs/specs/agent-environments/state-writes/spec.md)
- [src/application/EvidenceBundleCommands.ts](src/application/EvidenceBundleCommands.ts)
- [src/application/EvidenceBundleFiles.ts](src/application/EvidenceBundleFiles.ts)
- [src/application/JsonFiles.ts](src/application/JsonFiles.ts)
- [src/application/JsonInputFile.ts](src/application/JsonInputFile.ts)
- [src/application/environment/environmentBuild.test.ts](src/application/environment/environmentBuild.test.ts)
- [src/application/environment/environmentState.test.ts](src/application/environment/environmentState.test.ts)
- [src/application/environment/environmentStateDocument.ts](src/application/environment/environmentStateDocument.ts)
- [src/application/environment/environmentStateStore.ts](src/application/environment/environmentStateStore.ts)
- [src/application/environment/environmentStateWriteRefusals.test.ts](src/application/environment/environmentStateWriteRefusals.test.ts)
- [src/application/environment/environmentToolAnswer.ts](src/application/environment/environmentToolAnswer.ts)
- [src/application/investigation/EvidenceLedger.residualUnknown.test.ts](src/application/investigation/EvidenceLedger.residualUnknown.test.ts)
- [src/application/investigation/EvidenceLedger.test.ts](src/application/investigation/EvidenceLedger.test.ts)
- [src/application/investigation/EvidenceLedger.ts](src/application/investigation/EvidenceLedger.ts)
- [src/application/investigation/InvestigationEvidence.test.ts](src/application/investigation/InvestigationEvidence.test.ts)
- [src/application/investigation/InvestigationEvidence.ts](src/application/investigation/InvestigationEvidence.ts)
- [src/application/investigation/InvestigationRecordPort.ts](src/application/investigation/InvestigationRecordPort.ts)
- [src/application/investigation/InvestigationRecords.test.ts](src/application/investigation/InvestigationRecords.test.ts)
- [src/application/investigation/InvestigationRecords.ts](src/application/investigation/InvestigationRecords.ts)
- [src/application/investigation/UnknownEvidence.ts](src/application/investigation/UnknownEvidence.ts)
- [src/cli/analysisEvidenceDelivery.ts](src/cli/analysisEvidenceDelivery.ts)
- [src/domain/analysisSnapshot.test.ts](src/domain/analysisSnapshot.test.ts)
- [src/domain/analysisSnapshot.ts](src/domain/analysisSnapshot.ts)
- [src/domain/analysisView/environmentStateWriteDocument.ts](src/domain/analysisView/environmentStateWriteDocument.ts)
- [src/domain/analysisView/environmentStateWrites.ts](src/domain/analysisView/environmentStateWrites.ts)
- [src/domain/evidence.test.ts](src/domain/evidence.test.ts)
- [src/domain/evidence.ts](src/domain/evidence.ts)
- [src/domain/evidenceBundle.test.ts](src/domain/evidenceBundle.test.ts)
- [src/domain/evidenceBundle.ts](src/domain/evidenceBundle.ts)
- [src/domain/evidenceSubject.test.ts](src/domain/evidenceSubject.test.ts)
- [src/domain/evidenceSubject.ts](src/domain/evidenceSubject.ts)
- [src/domain/jsonSerialization.test.ts](src/domain/jsonSerialization.test.ts)
- [src/domain/jsonSerialization.ts](src/domain/jsonSerialization.ts)
- [src/domain/jsonValue.test.ts](src/domain/jsonValue.test.ts)
- [src/domain/jsonValue.ts](src/domain/jsonValue.ts)
- [src/server/registerSessionRecordTools.ts](src/server/registerSessionRecordTools.ts)
- [tests/acceptance/derivedEvidenceReplay.test.ts](tests/acceptance/derivedEvidenceReplay.test.ts)
- [tests/boundary/filesystem/analysisSnapshotInput.test.ts](tests/boundary/filesystem/analysisSnapshotInput.test.ts)
- [tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts](tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts)
- [tests/boundary/filesystem/evidenceBundleFiles.test.ts](tests/boundary/filesystem/evidenceBundleFiles.test.ts)
- [tests/boundary/filesystem/jsonStreamCancellation.test.ts](tests/boundary/filesystem/jsonStreamCancellation.test.ts)
- [tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts](tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts)
- [tests/boundary/mcp/evidenceBundleInline.test.ts](tests/boundary/mcp/evidenceBundleInline.test.ts)
- [tests/boundary/mcp/evidenceImportCancellation.test.ts](tests/boundary/mcp/evidenceImportCancellation.test.ts)
- [tests/boundary/mcp/evidenceImportLifecycle.test.ts](tests/boundary/mcp/evidenceImportLifecycle.test.ts)
- [tests/boundary/mcp/investigationEvidenceReferencesMcp.test.ts](tests/boundary/mcp/investigationEvidenceReferencesMcp.test.ts)
- [tests/boundary/mcp/serverUnknownsMcp.test.ts](tests/boundary/mcp/serverUnknownsMcp.test.ts)
- [tests/composition/analysis-sessions/investigationRecords.test.ts](tests/composition/analysis-sessions/investigationRecords.test.ts)
- [tests/fixtures/composedWorkflowEvidence.ts](tests/fixtures/composedWorkflowEvidence.ts)
- [tests/process-global/bundleComparisonFailures.test.ts](tests/process-global/bundleComparisonFailures.test.ts)
- [tests/process-global/managedBundleReadGuards.test.ts](tests/process-global/managedBundleReadGuards.test.ts)

</details>



This page details the lifecycle of binary analysis sessions, the management of unknown findings, and the import, export, and comparison of evidence bundles within REA. It covers the `open_binary`, `close_binary`, and `binary_session` lifecycle tools, as well as the unknown registry, the `EvidenceLedger`, and evidence bundle commands.

Sources: `[src/application/binary/BinarySession.ts:157-192]()`, `[src/application/investigation/EvidenceLedger.ts:66-123]`, `[src/application/EvidenceBundleCommands.ts:44-104]()`

## The BinarySession Lifecycle

The `BinarySession` class owns the single active analysis target shared by CLI and MCP adapters. It manages state transitions of the underlying analysis provider process, ensuring serialized target switching and active call draining.

### Serialized Transitions and Fast-Path Liveness
Because analysis providers are bound to specific processes, target transitions are serialized through a promise chain (`#transition`). A failed switch safely cleans up resources and preserves error state.

### Call Draining
Before tearing down or switching targets, active tool executions tracked in `#calls` are drained to prevent dangling RPC requests.

Sources: `[src/application/binary/BinarySession.ts:157-192]()`

## Tool Reference

### Session Management Tools

| Tool Name | Purpose | Key Output Fields |
| :--- | :--- | :--- |
| `open_binary` | Open a local executable, application bundle, archive, JavaScript, source map, plist, or analysis database after validation. | `path`, `sha256`, `format`, `loaderArgs` |
| `close_binary` | Optionally write a provider-neutral analysis snapshot, then close the active target and every provider resource. | `ok: true` |
| `binary_session` | Report the complete current target, provider, capability availability, client-feature, analysis, and server-identity status. | `open`, `path`, `kind`, `architecture`, `capabilities` |

Sources: `[src/contracts/sessionToolContracts.ts:68-105]()`, `[src/application/binary/BinarySession.ts:157-192]()`

### Unknown Registry Tools

REA maintains an unknown registry via `EvidenceLedger` to track residual unknowns identified during analysis.

| Tool Name | Purpose | Key Input Fields | Key Output Fields |
| :--- | :--- | :--- | :--- |
| `record_unknown` | Record a new residual unknown, optionally linking it to a specific binary target. | `question`, `severity`, `domain`, `supporting_evidence_ids` | `unknown_id`, `revision`, `scope_digest` |
| `update_unknown` | Update the status or resolution of an existing residual unknown. | `unknown_id`, `expected_revision`, `status`, `severity`, `resolution` | `unknown_id`, `revision`, `scope_digest` |
| `list_unknowns` | List residual unknowns, optionally filtered by status, severity, or domain. | `status`, `severity`, `domain` | Array of `ResidualUnknown` objects |
| `verify_unknown_resolution` | Revalidate the resolution of a specific unknown, ensuring all supporting evidence is still present and valid. | `unknown_id` | `unknown_id`, `status`, `resolution_valid` |

Sources: `[src/contracts/sessionToolContracts.ts:14-36]()`, `[src/application/investigation/EvidenceLedger.ts:66-123]()`, `[src/server/registerSessionRecordTools.ts:157-202]()`

### Evidence Bundle Tools

Evidence bundles are canonical, byte-stable JSON files encapsulating evidence records and unknown findings `[src/domain/evidenceBundle.ts:45-53]()`.

| Tool Name | Purpose | Key Input Fields | Key Output Fields |
| :--- | :--- | :--- | :--- |
| `export_evidence_bundle` | Atomically write the session's deterministic Evidence bundle to the requested local path `[src/server/registerSessionRecordTools.ts:44-79]()`. | `path`, `overwrite` | `path`, `bytes`, `records`, `unknowns` |
| `import_evidence_bundle` | Read the JSON bundle at the supplied local path, validate every Evidence ID and canonical manifest, then atomically merge it `[src/server/registerSessionRecordTools.ts:105-155]()`. | `path` | `imported`, `unknowns_added`, `total` |

Sources: `[src/contracts/sessionToolContracts.ts:60-103]()`, `[src/application/EvidenceBundleCommands.ts:44-104]()`, `[src/server/registerSessionRecordTools.ts:36-155]()`

## Evidence Ledger and Bundle Management

The `EvidenceLedger` class manages session-owned sets of immutable evidence records and residual unknowns `[src/application/investigation/EvidenceLedger.ts:74-86]()`. 

### Bundle Serialization and Import
Evidence records are frozen and indexed by `evidence_id`. The `createImmutableEvidenceBundle` function validates record uniqueness, checks unknown graphs, and projects bundles into a deterministic, sorted representation where record order has no semantics `[src/domain/evidenceBundle.ts:80-100]()`, `[src/domain/evidenceBundle.ts:103-158]()`. File-level I/O is handled via `EvidenceBundleFiles.ts` and associated JSON file readers/writers `[src/application/EvidenceBundleFiles.ts:57-131]()`, `[src/application/JsonFiles.ts:80-120]()`.

Sources: `[src/application/investigation/EvidenceLedger.ts:74-185]`, `[src/domain/evidenceBundle.ts:80-158]`, `[src/application/EvidenceBundleFiles.ts:57-131]()`

## Architecture and Data Flow

### Natural Language Space to Code Entity Space: Session Transition

```mermaid
graph TD
    UserNL[""Open the binary at /usr/bin/ls""] --> OpenTool["openBinaryInputSchema"]
    UserNL2[""Close the current binary""] --> CloseTool["closeBinaryInputSchema"]
    UserNL3[""What is the current session status?""] --> SessionTool["binarySessionInputSchema"]

    OpenTool --> SessionOpen["BinarySession"]
    SessionOpen --> ParseBinaryTarget["parseBinaryTarget()"]
    SessionOpen --> DrainCalls["#calls"]

    CloseTool --> SessionClose["BinarySession"]
    SessionClose --> DrainCalls

    SessionTool --> SessionStatus["BinarySession"]
```
Sources: `[src/application/binary/BinarySession.ts:157-192]`, `[src/contracts/sessionToolContracts.ts:68-93]()`

### Natural Language Space to Code Entity Space: Evidence Management

```mermaid
graph TD
    UserExport[""Export evidence to /tmp/bundle.json""] --> ExportTool["exportEvidenceBundleCommand()"]
    UserImport[""Import evidence from /tmp/bundle.json""] --> ImportTool["importEvidenceBundleCommand()"]
    UserRecordUnknown[""Record unknown findings""] --> RecordUnknownTool["EvidenceLedger.record()"]

    ExportTool --> ExportCmd["createImmutableEvidenceBundle()"]
    ImportTool --> ImportCmd["EvidenceLedger.import()"]
    RecordUnknownTool --> LedgerRec["EvidenceLedger"]
```
Sources: `[src/application/EvidenceBundleCommands.ts:44-66]`, `[src/application/EvidenceBundleCommands.ts:69-104]`, `[src/application/investigation/EvidenceLedger.ts:100-123]`, `[src/domain/evidenceBundle.ts:80-100]()`

## Implementation Details

### `BinarySessionPort`
`BinarySession` implements `BinarySessionPort`, extending `AnalysisOperationPort` to act as a transparent proxy. It ensures transitions complete before forwarding execution requests to the active client `[src/application/binary/BinarySession.ts:157-192]()`.

### Error Handling
Operations attempted without an active binary throw or return appropriate error structures. Aborted operations via `AbortSignal` yield cancellation errors `[src/application/binary/BinarySession.ts:116-120]()`, and file operations preserve cleanup ownership through `EvidenceFileError` and `AnalysisCancelledError` `[src/application/JsonFiles.ts:152-200]()`.

Sources: `[src/application/binary/BinarySession.ts:116-192]()`, `[src/application/JsonFiles.ts:152-200]()`

---

# Page: CLI Command Surface

# CLI Command Surface

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/bundle-runtime.mjs](scripts/bundle-runtime.mjs)
- [scripts/prepack.mjs](scripts/prepack.mjs)
- [scripts/rea.mjs](scripts/rea.mjs)
- [scripts/verify/javascript/output.mjs](scripts/verify/javascript/output.mjs)
- [src/application/Utf8JsonInput.ts](src/application/Utf8JsonInput.ts)
- [src/cli.ts](src/cli.ts)
- [src/cli/analysisSelector.ts](src/cli/analysisSelector.ts)
- [src/cli/cliEvidencePublication.ts](src/cli/cliEvidencePublication.ts)
- [src/cli/cliOutputFormatter.ts](src/cli/cliOutputFormatter.ts)
- [src/cli/cliResultOutput.ts](src/cli/cliResultOutput.ts)
- [src/cli/completions.ts](src/cli/completions.ts)
- [src/cli/coreAnalysisCommands.ts](src/cli/coreAnalysisCommands.ts)
- [src/cli/coreBinaryCommands.ts](src/cli/coreBinaryCommands.ts)
- [src/cli/coreNativeCommands.ts](src/cli/coreNativeCommands.ts)
- [src/cli/electronCommands.ts](src/cli/electronCommands.ts)
- [src/cli/explicitSensitiveArguments.ts](src/cli/explicitSensitiveArguments.ts)
- [src/cli/javascriptApplicationAnalysis.ts](src/cli/javascriptApplicationAnalysis.ts)
- [src/cli/jsonLines.ts](src/cli/jsonLines.ts)
- [src/cli/jsonLinesOutput.ts](src/cli/jsonLinesOutput.ts)
- [src/cli/jsonOutput.ts](src/cli/jsonOutput.ts)
- [src/cli/mcpBuiltinCommands.ts](src/cli/mcpBuiltinCommands.ts)
- [src/cli/utilityCommands.ts](src/cli/utilityCommands.ts)
- [src/cliBrowserScenarioCommands.ts](src/cliBrowserScenarioCommands.ts)
- [src/cliBuiltinArguments.ts](src/cliBuiltinArguments.ts)
- [src/cliHostInputs.test.ts](src/cliHostInputs.test.ts)
- [src/cliJsonInput.ts](src/cliJsonInput.ts)
- [src/cliObservationOptions.test.ts](src/cliObservationOptions.test.ts)
- [src/cliObservationOptions.ts](src/cliObservationOptions.ts)
- [src/cliOutput.ts](src/cliOutput.ts)
- [src/contracts/browserScenarioToolContracts.ts](src/contracts/browserScenarioToolContracts.ts)
- [src/domain/evidenceCompletionLedger.test.ts](src/domain/evidenceCompletionLedger.test.ts)
- [src/mcpDoctorOptions.ts](src/mcpDoctorOptions.ts)
- [src/process/BoundedFileBytes.ts](src/process/BoundedFileBytes.ts)
- [src/server/registerBrowserScenarioTool.ts](src/server/registerBrowserScenarioTool.ts)
- [tests/acceptance/browser/observationDurationCli.test.ts](tests/acceptance/browser/observationDurationCli.test.ts)
- [tests/acceptance/jsonLinesCli.test.ts](tests/acceptance/jsonLinesCli.test.ts)
- [tests/boundary/cli/analysisSelectorCli.test.ts](tests/boundary/cli/analysisSelectorCli.test.ts)
- [tests/boundary/cli/analyzeAppBundlePathCli.test.ts](tests/boundary/cli/analyzeAppBundlePathCli.test.ts)
- [tests/boundary/cli/cliInputSchemaRequired.test.ts](tests/boundary/cli/cliInputSchemaRequired.test.ts)
- [tests/boundary/cli/cliJavaScriptResourceClose.test.ts](tests/boundary/cli/cliJavaScriptResourceClose.test.ts)
- [tests/boundary/cli/cliJsonStdinCli.test.ts](tests/boundary/cli/cliJsonStdinCli.test.ts)
- [tests/boundary/cli/cliOptionAliases.test.ts](tests/boundary/cli/cliOptionAliases.test.ts)
- [tests/boundary/cli/cliOutput.test.ts](tests/boundary/cli/cliOutput.test.ts)
- [tests/boundary/cli/cliOutputFormatter.test.ts](tests/boundary/cli/cliOutputFormatter.test.ts)
- [tests/boundary/cli/completions.test.ts](tests/boundary/cli/completions.test.ts)
- [tests/boundary/cli/defaultAmpRegistration.test.ts](tests/boundary/cli/defaultAmpRegistration.test.ts)
- [tests/boundary/cli/dispatcher.test.ts](tests/boundary/cli/dispatcher.test.ts)
- [tests/boundary/cli/electronCli.test.ts](tests/boundary/cli/electronCli.test.ts)
- [tests/boundary/cli/explicitSensitiveArgumentsCli.test.ts](tests/boundary/cli/explicitSensitiveArgumentsCli.test.ts)
- [tests/boundary/cli/filteredArrayOutput.test.ts](tests/boundary/cli/filteredArrayOutput.test.ts)
- [tests/boundary/cli/formattingRecovery.test.ts](tests/boundary/cli/formattingRecovery.test.ts)
- [tests/boundary/cli/javascriptApplicationJsonOutput.test.ts](tests/boundary/cli/javascriptApplicationJsonOutput.test.ts)
- [tests/boundary/cli/javascriptApplicationPathAdmission.test.ts](tests/boundary/cli/javascriptApplicationPathAdmission.test.ts)
- [tests/boundary/cli/jsonInputSize.test.ts](tests/boundary/cli/jsonInputSize.test.ts)
- [tests/boundary/cli/jsonInputStatus.test.ts](tests/boundary/cli/jsonInputStatus.test.ts)
- [tests/boundary/cli/jsonLinesOutput.test.ts](tests/boundary/cli/jsonLinesOutput.test.ts)
- [tests/boundary/cli/jsonOutput.test.ts](tests/boundary/cli/jsonOutput.test.ts)
- [tests/boundary/cli/markdownArgumentErrors.test.ts](tests/boundary/cli/markdownArgumentErrors.test.ts)
- [tests/boundary/cli/markdownLiteralCells.test.ts](tests/boundary/cli/markdownLiteralCells.test.ts)
- [tests/boundary/cli/markdownNestedFacts.test.ts](tests/boundary/cli/markdownNestedFacts.test.ts)
- [tests/boundary/cli/mcpAddDiscovery.test.ts](tests/boundary/cli/mcpAddDiscovery.test.ts)
- [tests/boundary/cli/mcpAddOptionValidation.test.ts](tests/boundary/cli/mcpAddOptionValidation.test.ts)
- [tests/boundary/cli/nativeUiScenarioInputCli.test.ts](tests/boundary/cli/nativeUiScenarioInputCli.test.ts)
- [tests/boundary/cli/referenceSourceSummary.test.ts](tests/boundary/cli/referenceSourceSummary.test.ts)
- [tests/boundary/filesystem/boundedFileBytes.test.ts](tests/boundary/filesystem/boundedFileBytes.test.ts)
- [tests/boundary/filesystem/cliJsonInput.test.ts](tests/boundary/filesystem/cliJsonInput.test.ts)
- [tests/boundary/filesystem/referenceSourceVcs.test.ts](tests/boundary/filesystem/referenceSourceVcs.test.ts)
- [tests/boundary/javascript/javascriptSelectedPathEvidence.test.ts](tests/boundary/javascript/javascriptSelectedPathEvidence.test.ts)
- [tests/boundary/mcp/browserScenarioInputDiagnosticsMcp.test.ts](tests/boundary/mcp/browserScenarioInputDiagnosticsMcp.test.ts)
- [tests/boundary/process/runtimeBundle.test.ts](tests/boundary/process/runtimeBundle.test.ts)
- [tests/fixtures/cliJsonStdinProbe.mjs](tests/fixtures/cliJsonStdinProbe.mjs)
- [tests/process-global/cliJsonInputStatus.test.ts](tests/process-global/cliJsonInputStatus.test.ts)
- [tests/process-global/javascriptFilesystemErrors.test.ts](tests/process-global/javascriptFilesystemErrors.test.ts)
- [tests/support/cli/cliCommandSessionWorker.mjs](tests/support/cli/cliCommandSessionWorker.mjs)

</details>



This page details how REA's Command Line Interface (CLI) commands are structured, registered, and dispatched across domains, including core analysis, utility, artifact, managed, firmware, browser, Electron, Android, application, setup, and evidence. It also covers conventions for JSON input, path resolution, output streaming options, and how errors and status are projected to the user.

## Command Registration by Domain

REA organizes its CLI commands into logical domains within `src/cli.ts` [src/cli.ts:40-70](), constructed via the `incur` framework (`Cli.create`) [src/cli.ts:111-134]() and dispatched via `scripts/rea.mjs` [scripts/rea.mjs:1-20]().

### Core Analysis and Binary Commands

Core analysis and binary commands provide fundamental operations for binary inspection, including procedure identification, instruction retrieval, string searches, and cross-references. They are registered by `registerCoreAnalysisCommands` [src/cli/coreAnalysisCommands.ts:16](), `registerCoreBinaryCommands` [src/cli/coreBinaryCommands.ts:53-66](), and `registerCoreNativeCommands` [src/cli/coreNativeCommands.ts:49-53]().

Sources:
* [src/cli.ts:40-70]()
* [src/cli/coreAnalysisCommands.ts:16]()
* [src/cli/coreBinaryCommands.ts:53-66]()
* [src/cli/coreNativeCommands.ts:49-53]()

### Utility and Native Commands

Utility commands provide auxiliary capabilities such as capability discovery, native call management, and live native UI inspection or scenario execution (`observe-native-ui` and `capture-native-ui-scenario`) [src/cli/utilityCommands.ts:38-50](), [src/cli/utilityCommands.ts:102-160]().

Sources:
* [src/cli.ts:40-70]()
* [src/cli/utilityCommands.ts:38-50]()
* [src/cli/utilityCommands.ts:102-160]()

### Artifact Commands

Artifact commands handle unpacking, inspecting, and extracting compressed archives, disk structures, and container formats (zip, asar, dmg, pkg) via `registerArtifactCommands` [src/cli/artifactCommands.ts:1-43]() and associated binary adapters.

Sources:
* [src/cli.ts:40-70]()
* [src/cli/artifactCommands.ts:1-43]()

### Managed (.NET) Commands

Managed commands focus on analyzing .NET assemblies, metadata heaps, member inspectors, and comparing managed artifacts across builds. They are registered by `registerManagedCommands` [src/cli/managedCommands.ts:44-50]().

Sources:
* [src/cli.ts:40-70]()
* [src/cli/managedCommands.ts:44-50]()

### Firmware Commands

Firmware commands unpack and inspect embedded firmware images, filesystem regions, and binwalk/unblob inspection layers through `registerFirmwareCommands` [src/cli/firmwareCommands.ts:1-46]().

Sources:
* [src/cli.ts:40-70]()
* [src/cli/firmwareCommands.ts:1-46]()

### Browser and Electron Commands

Browser and Electron commands facilitate CDP observations, Playwright workflows, packaged Electron binary inspection, fuse extraction (`inspect-electron-fuses`), and active application scenario execution (`capture-electron-scenario`). They are registered by `registerBrowserCommands` [src/cli/browserCommands.ts:56]() and `registerElectronCommands` [src/cli/electronCommands.ts:47-62]().

Sources:
* [src/cli.ts:40-70]()
* [src/cli/electronCommands.ts:47-62]()
* [src/cli/electronCommands.ts:64-94]()
* [src/cli/electronCommands.ts:106-176]()

### Android and Application Commands

Android commands provide APK analysis via JADX integration and ADB device inspection workflows. Application commands coordinate higher-level multi-step operations like feature tracing and version comparisons. They are registered via `registerAndroidCommands` [src/cli/androidCommands.ts:1-40]() and `registerApplicationCommands` [src/cli/applicationCommands.ts:25-28]().

Sources:
* [src/cli.ts:40-70]()
* [src/cli/androidCommands.ts:1-40]()
* [src/cli/applicationCommands.ts:25-28]()

### Setup and Evidence Commands

Setup commands manage initial configuration, diagnostics (`doctor`), and maintenance workflows [src/cli/setupCommands.ts:1-40](). Evidence commands handle investigation ledgers, evidence bundle import/export, and publication receipts [src/cliEvidenceCommands.ts:1-50]().

Sources:
* [src/cli.ts:40-70]()
* [src/cli/setupCommands.ts:1-40]()
* [src/cliEvidenceCommands.ts:1-50]()

## CLI Command Registration and Dispatch Architecture

The following diagram bridges the natural language space to specific TypeScript code entities and registration functions responsible for building REA's command surface.

Title: "CLI Command Registration Flow"
```mermaid
graph TD
    reaMjs["scripts/rea.mjs"] -->|Dispatch Runtime| mainTs["src/main.ts"]
    reaMjs -->|Dispatch Incur| cliTs["src/cli.ts"]
    cliTs -->|createCli| incurCreate["Cli.create"]
    incurCreate -->|registerCoreBinaryCommands| coreBinaryCmd["src/cli/coreBinaryCommands.ts"]
    incurCreate -->|registerUtilityCommands| utilityCmd["src/cli/utilityCommands.ts"]
    incurCreate -->|registerElectronCommands| electronCmd["src/cli/electronCommands.ts"]
    coreBinaryCmd -->|CLI_COMMANDS.analyze| analyzeCommand["CLI analyze route"]
    utilityCmd -->|CLI_COMMANDS.observeNativeUi| observeUiCommand["CLI observe_native_ui route"]
    electronCmd -->|CLI_COMMANDS.captureElectronScenario| captureElectronCommand["CLI capture_electron_scenario route"]
```
Sources:
* [scripts/rea.mjs:1-106]()
* [src/cli.ts:111-134]()
* [src/cli/coreBinaryCommands.ts:53-66]()
* [src/cli/utilityCommands.ts:38-50]()
* [src/cli/electronCommands.ts:47-62]()

## JSON Input Conventions and Path Resolution

Many REA CLI commands accept JSON input, either directly as an inline string or read from a file path (or standard input via `-`). 

The `parseCliJsonInput` function handles this resolution [src/cliJsonInput.ts:31-43](). It attempts to parse the value as inline JSON first; upon failure, it treats the string as a filesystem path, reading and parsing its contents safely. When JSON inputs contain relative file or directory paths, `resolveCliJsonPaths` resolves them against the runtime environment prior to Zod schema validation [src/cli/electronCommands.ts:131-143]().

Title: "JSON Input Parsing and Path Resolution Architecture"
```mermaid
graph TD
    cliInput["CLI Command Input String"] -->|parseCliJsonInput| inlineCheck{"Is inline JSON?"}
    inlineCheck -- "Yes" --> safeParse["safeParseJson"]
    inlineCheck -- "No" --> sourceCheck{"Input is '-'?"}
    sourceCheck -- "Yes" --> readStdin["readCliJsonStdin"]
    sourceCheck -- "No" --> readFile["readJsonInputFile"]
    safeParse --> resolvedObj["Parsed JSON Object"]
    readStdin --> resolvedObj
    readFile --> resolvedObj
    resolvedObj -->|resolveCliJsonPaths| pathResolve["resolveCliJsonPaths"]
    pathResolve --> zodParse["Zod Schema Validation"]
    zodParse --> domainExec["Domain Workflow Execution"]
```
Sources:
* [src/cliJsonInput.ts:31-43]()
* [src/cli/electronCommands.ts:131-143]()

## Error, Status Projection, and Output Streaming

REA projects internal domain errors into structured, user-friendly responses. The `projectAnalysisError` function transforms internal errors into projected error shapes [src/cli/cliResultOutput.ts:24-26]().

Command results are processed and streamed by `streamCliCommandResults` [src/cli/cliResultOutput.ts:88-98]() which wraps registered command handlers, manages execution duration metrics, handles output formatting (`json`, `jsonl`, `yaml`, `toon`, `md`, `csv`, `tsv`) via `renderCliDocument` [src/cliOutput.ts:46-53](), and enforces memory/token windows.

### Example Error Projection

When validation fails or an input error occurs, output is rendered as a structured JSON object or plain text report depending on the selected format:

```json
{
  "error": "Application workflow failed",
  "analysis_error": {
    "kind": "input-validation",
    "operation": "capture_native_ui_scenario",
    "issues": [
      {
        "path": ["steps"],
        "reason": "invalid_format",
        "expected": "JSON"
      }
    ]
  }
}
```
Sources:
* [src/cli/cliResultOutput.ts:24-98]()
* [src/cliOutput.ts:46-53]()
* [src/cli/utilityCommands.ts:168-174]()

---

# Page: Analysis Providers

# Analysis Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/AnalysisProvider.ts](src/application/AnalysisProvider.ts)
- [src/application/DirectAnalysis.ts](src/application/DirectAnalysis.ts)
- [src/application/SourceLimitations.ts](src/application/SourceLimitations.ts)
- [src/application/WorkflowEvidence.test.ts](src/application/WorkflowEvidence.test.ts)
- [src/application/WorkflowEvidence.ts](src/application/WorkflowEvidence.ts)
- [src/application/binary/AnalysisProviderEvaluation.ts](src/application/binary/AnalysisProviderEvaluation.ts)
- [src/application/binary/AnalysisProviderRegistry.test.ts](src/application/binary/AnalysisProviderRegistry.test.ts)
- [src/application/binary/AnalysisProviderRegistry.ts](src/application/binary/AnalysisProviderRegistry.ts)
- [src/application/binary/AnalysisSnapshotCache.test.ts](src/application/binary/AnalysisSnapshotCache.test.ts)
- [src/application/binary/AnalysisSnapshotCache.ts](src/application/binary/AnalysisSnapshotCache.ts)
- [src/application/binary/BinarySession.ts](src/application/binary/BinarySession.ts)
- [src/application/binary/BinarySessionOpen.ts](src/application/binary/BinarySessionOpen.ts)
- [src/application/binary/BinarySessionRecords.ts](src/application/binary/BinarySessionRecords.ts)
- [src/application/binary/BinarySessionStatus.test.ts](src/application/binary/BinarySessionStatus.test.ts)
- [src/application/binary/BinarySessionStatus.ts](src/application/binary/BinarySessionStatus.ts)
- [src/application/binary/SessionProviderRouter.ts](src/application/binary/SessionProviderRouter.ts)
- [src/composition/capabilityDeclarations.ts](src/composition/capabilityDeclarations.ts)
- [src/composition/capabilityServices.ts](src/composition/capabilityServices.ts)
- [src/contracts/toolOutputSchemaPrimitives.ts](src/contracts/toolOutputSchemaPrimitives.ts)
- [src/domain/investigationProviders.ts](src/domain/investigationProviders.ts)
- [src/domain/providerSelectionError.ts](src/domain/providerSelectionError.ts)
- [src/erlang/BeamProvider.ts](src/erlang/BeamProvider.ts)
- [src/firmware/devicetree/DevicetreeProvider.ts](src/firmware/devicetree/DevicetreeProvider.ts)
- [src/go/GoBinaryProvider.ts](src/go/GoBinaryProvider.ts)
- [src/native/NativeMacOSProviderInput.test.ts](src/native/NativeMacOSProviderInput.test.ts)
- [src/native/NativeMacOSProviderMetadata.ts](src/native/NativeMacOSProviderMetadata.ts)
- [src/native/apple/AppleIpsProvider.ts](src/native/apple/AppleIpsProvider.ts)
- [src/native/elf/ElfNotesProvider.ts](src/native/elf/ElfNotesProvider.ts)
- [src/native/elf/KernelModuleProvider.ts](src/native/elf/KernelModuleProvider.ts)
- [src/native/exports/NativeExportsProvider.ts](src/native/exports/NativeExportsProvider.ts)
- [src/native/pe/PeCertificatesProvider.ts](src/native/pe/PeCertificatesProvider.ts)
- [src/native/pe/PeImportsProvider.ts](src/native/pe/PeImportsProvider.ts)
- [src/native/pe/PeLoadConfigProvider.ts](src/native/pe/PeLoadConfigProvider.ts)
- [src/native/pe/PeResourcesProvider.ts](src/native/pe/PeResourcesProvider.ts)
- [src/python/PythonPycProvider.ts](src/python/PythonPycProvider.ts)
- [src/rust/RustBinaryProvider.ts](src/rust/RustBinaryProvider.ts)
- [src/server/registerEnhancedTools.ts](src/server/registerEnhancedTools.ts)
- [src/server/registerOfficialTools.ts](src/server/registerOfficialTools.ts)
- [tests/acceptance/tools/localToolContracts.test.ts](tests/acceptance/tools/localToolContracts.test.ts)
- [tests/boundary/filesystem/directAnalysisSnapshotReplay.test.ts](tests/boundary/filesystem/directAnalysisSnapshotReplay.test.ts)
- [tests/boundary/filesystem/pythonBeamCleanup.test.ts](tests/boundary/filesystem/pythonBeamCleanup.test.ts)
- [tests/boundary/mcp/enhancedTools.limitations.test.ts](tests/boundary/mcp/enhancedTools.limitations.test.ts)
- [tests/boundary/mcp/ghidraNativeApiMcp.test.ts](tests/boundary/mcp/ghidraNativeApiMcp.test.ts)
- [tests/boundary/mcp/providerSelectionMcp.test.ts](tests/boundary/mcp/providerSelectionMcp.test.ts)
- [tests/composition/analysis-sessions/binarySession.test.ts](tests/composition/analysis-sessions/binarySession.test.ts)
- [tests/process-global/pwntoolsCliRemediation.test.ts](tests/process-global/pwntoolsCliRemediation.test.ts)
- [tests/process-global/stableArtifactConsumers.test.ts](tests/process-global/stableArtifactConsumers.test.ts)

</details>



REA implements a "bring-your-own" (BYO) provider model, allowing the integration of various external and internal analysis engines behind a unified domain contract. This parent page provides a high-level overview of provider identity, capability descriptors, selection logic, analysis profiles, process ownership, and the `bridge/` directory assets. Detailed implementation specifics for individual providers are covered in the child sections below.

## Provider Identity and Capability Descriptors

Each analysis engine in REA is identified by a structured `ProviderIdentity` comprising an `id`, a display `name`, and an optional `version` string [src/contracts/toolOutputSchemaPrimitives.ts:119-123](). Providers register their supported capabilities using `CapabilityDescriptor` objects, which declare operations, cache policies, and tool effects such as artifact mutation or filesystem access [src/application/binary/AnalysisProviderRegistry.ts:81-86]().

The application maps requests to providers through capability matching against `AnalysisOperation` definitions, ensuring that commands are only dispatched to clients capable of executing them [src/application/AnalysisProvider.ts:59-68]().

```mermaid
---
title: "Provider Capability Discovery Architecture"
---
graph TD
    subgraph "Domain & Application Layer"
        A[""AnalysisProviderRegistry (src/application/binary/AnalysisProviderRegistry.ts)""] --> B[""CapabilityDescriptor (src/application/AnalysisProvider.ts)""];
        B --> C[""AnalysisOperation (src/application/AnalysisProvider.ts)""];
    end

    subgraph "Concrete Provider Implementations"
        B --> D[""GhidraProvider (src/ghidra/GhidraProvider.ts)""];
        B --> E[""NativeMacOSProvider (src/native/NativeMacOSProvider.ts)""];
        B --> F[""ManagedStaticProvider (src/managed/ManagedStaticProvider.ts)""];
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
    style F fill:none,stroke:#333,stroke-width:2px
```
Sources:
- [src/contracts/toolOutputSchemaPrimitives.ts:119-123]()
- [src/application/binary/AnalysisProviderRegistry.ts:81-86]()
- [src/application/AnalysisProvider.ts:59-68]()

## Provider Selection and Analysis Profiles

Provider selection is orchestrated by routing layers that inspect the target binary format, configuration parameters, and environment constraints using `AnalysisProviderRegistry` [src/application/binary/AnalysisProviderRegistry.ts:119-126](). Once a provider client is instantiated for a session, it remains bound to that target through `BinarySession` to prevent unsafe mixing of internal analysis contexts [src/application/binary/BinarySession.ts:178-185]().

An `AnalysisProfileCommitment` links the session state to specific provider parameters and versions, ensuring that cached analysis snapshots and evidence records can be reliably replayed or verified via `AnalysisSnapshotCache` [src/application/binary/AnalysisSnapshotCache.ts:1-34]().

```mermaid
---
title: "Session Routing and Profile Commitment"
---
graph TD
    subgraph "Routing and Session State"
        A[""parseBinaryTarget (src/application/BinaryTargetResolver.ts)""] --> B[""SessionProviderRouter (src/application/binary/SessionProviderRouter.ts)""];
        B --> C[""BinarySession (src/application/binary/BinarySession.ts)""];
        C --> D[""AnalysisProfileCommitment (src/domain/analysisProfile.ts)""];
        D --> E[""AnalysisSnapshotCache (src/application/binary/AnalysisSnapshotCache.ts)""];
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
Sources:
- [src/application/binary/AnalysisProviderRegistry.ts:119-126]()
- [src/application/binary/BinarySession.ts:178-185]()
- [src/application/binary/AnalysisSnapshotCache.ts:1-34]()

## Process Ownership and Supervision

External analysis tools (such as Ghidra headless, JADX, GDB, or LLDB) run as managed child processes. REA uses owned command runners and process supervisors to control process lifecycles, enforce timeout deadlines, and capture stdout/stderr output safely [src/native/pwntools/PwntoolsDecoder.ts:53-61]().

On POSIX platforms, processes are grouped into dedicated process groups; on Windows, owned job objects are utilized to guarantee that descendant processes are terminated cleanly upon session teardown or cancellation [src/native/pwntools/PwntoolsDecoder.ts:137-179]().

Sources:
- [src/native/pwntools/PwntoolsDecoder.ts:53-179]()

## `bridge/` Directory Assets

The `bridge/` directory houses ancillary code artifacts required to communicate with external runtimes and analysis frameworks:
- **Python bridges:** Hopper analysis scripts (`bridge/hopper_bridge.py`) interacting over Unix sockets, and pwndbg context helpers (`bridge/pwndbg/core_context.py`).
- **Java bridges:** Ghidra extension classes (`bridge/ghidra/*.java`) providing headless reflection and analysis routines.
- **Native helpers:** Platform-specific interface wrappers for dynamic observation.

For details, refer to the child pages below.

Sources:
- [src/native/pwntools/PwntoolsDecoder.ts:18-20]()

## Per-Provider Child Pages

REA supports a wide array of specialized analysis engines and runtime integration layers. Detailed information for each provider family is organized into the following child pages:

- [Hopper Provider](#4.1) — HopperProvider, BridgeLauncher injection, bootstrap, HopperClient Unix-socket NDJSON protocol, request queue and response stream, Linux X11/private display handling, bridge/hopper_bridge.py.
- [Ghidra Provider](#4.2) — GhidraLauncher headless launch, Java bridge (bridge/ghidra/*.java), socket transport and response buffering, installation/doctor probes, MIPS/PSP profiles, NativeAOT extensions, Windows packaged Ghidra.
- [Apple / Native macOS Provider](#4.3) — NativeMacOSProvider and xcrun command runners, Mach-O/otool/codesign/dyld parsers, plist parsing, Apple dispatch metadata (ObjC/Swift), Interface Builder and keyed-archive decoding, dylib resolution.
- [Managed (.NET) Provider](#4.4) — ManagedStaticProvider, ManagedPeReader, metadata heaps/inventory rows, member inspector and CIL decoding, native boundary inspection, member comparison across builds, managed workflow services.
- [Android, Firmware and IDA Providers](#4.5) — JADX provider/session/MCP transport for APKs, apktool resource decoding, ADB device analysis, binwalk/unblob firmware region inspection, and the IDA provider capability surface.
- [Debuggers and Dynamic Instrumentation](#4.6) — LLDB call tracing bridge, Frida instrumentation manager, GDB/Rizin debug sessions, pwndbg/pwntools recorded-crash providers, Cutter bridge, and their tool contracts and process ownership rules.
- [Additional Providers (Kuna, JEB, WASM, EVM, Flutter, Go/Rust)](#4.7) — Secondary provider adapters: Kuna session client and project reader, JEB MCP connection, WABT WASM artifact provider, evmole EVM interface adapter, Flutter build provider, Go/Rust binary commands, SQLite and signal/pcap capture adapters.
- [Specialized Format Inspectors (GPU, IL2CPP, Python, Models, Binary Diagnostics)](#4.8) — Format-specific inspectors not tied to an external tool: GPU code objects (PTX/AMD/clang offload bundles), IL2CPP metadata, Python .pyc parsing, GGUF/safetensors model artifacts, PE/ELF binary diagnostics (exports, resources, load config, certificates, ELF notes).
- [Windows Forensics: NTFS MFT and USN Journal](#4.9) — Offline NTFS metadata inspection: $MFT record/attribute parsing with fixups, attribute lists, USN journal (V2/V3/V4) decoding, MFT/journal correlation and timeline paging, NtfsJournalService caching, inspect_ntfs_journal tool and CLI, plus the Windows native addon and owned-process helpers.

Sources:
- [src/contracts/toolOutputSchemaPrimitives.ts:119-123]()
- [src/application/binary/AnalysisProviderRegistry.ts:81-126]()

---

# Page: Hopper Provider

# Hopper Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/hopper_bridge.py](bridge/hopper_bridge.py)
- [scripts/lib/real-hopper-source-binding.mjs](scripts/lib/real-hopper-source-binding.mjs)
- [scripts/verify-real-hopper-fat.mjs](scripts/verify-real-hopper-fat.mjs)
- [src/application/HopperDownload.test.ts](src/application/HopperDownload.test.ts)
- [src/application/HopperDownload.ts](src/application/HopperDownload.ts)
- [src/application/HopperReleaseFeed.test.ts](src/application/HopperReleaseFeed.test.ts)
- [src/application/HopperReleaseFeed.ts](src/application/HopperReleaseFeed.ts)
- [src/application/LinuxHopper.test.ts](src/application/LinuxHopper.test.ts)
- [src/application/LinuxHopper.ts](src/application/LinuxHopper.ts)
- [src/application/LinuxHopperPackageRuntime.test.ts](src/application/LinuxHopperPackageRuntime.test.ts)
- [src/application/LinuxHopperPublisher.test.ts](src/application/LinuxHopperPublisher.test.ts)
- [src/application/LinuxHopperPublisher.ts](src/application/LinuxHopperPublisher.ts)
- [src/application/MacHopper.test.ts](src/application/MacHopper.test.ts)
- [src/application/MacHopper.ts](src/application/MacHopper.ts)
- [src/application/SetupInstallFailure.test.ts](src/application/SetupInstallFailure.test.ts)
- [src/application/SetupInstallFailure.ts](src/application/SetupInstallFailure.ts)
- [src/domain/analysisSearch.ts](src/domain/analysisSearch.ts)
- [src/domain/apple/machoFatHeader.test.ts](src/domain/apple/machoFatHeader.test.ts)
- [src/domain/apple/machoImageSelection.ts](src/domain/apple/machoImageSelection.ts)
- [src/domain/hopperErrors.ts](src/domain/hopperErrors.ts)
- [src/domain/native/fileOffsetPartialObservation.ts](src/domain/native/fileOffsetPartialObservation.ts)
- [src/ghidra/GhidraResponseRouter.test.ts](src/ghidra/GhidraResponseRouter.test.ts)
- [src/ghidra/GhidraSocketConnection.ts](src/ghidra/GhidraSocketConnection.ts)
- [src/hopper/BridgeLauncher.ts](src/hopper/BridgeLauncher.ts)
- [src/hopper/HopperAnalysisProfile.test.ts](src/hopper/HopperAnalysisProfile.test.ts)
- [src/hopper/HopperAnalysisProfile.ts](src/hopper/HopperAnalysisProfile.ts)
- [src/hopper/HopperCleanup.test.ts](src/hopper/HopperCleanup.test.ts)
- [src/hopper/HopperCleanup.ts](src/hopper/HopperCleanup.ts)
- [src/hopper/HopperClient.ts](src/hopper/HopperClient.ts)
- [src/hopper/HopperFileOffset.ts](src/hopper/HopperFileOffset.ts)
- [src/hopper/HopperMachOImage.test.ts](src/hopper/HopperMachOImage.test.ts)
- [src/hopper/HopperMachOImage.ts](src/hopper/HopperMachOImage.ts)
- [src/hopper/HopperProvider.test.ts](src/hopper/HopperProvider.test.ts)
- [src/hopper/HopperProvider.ts](src/hopper/HopperProvider.ts)
- [src/hopper/HopperRegexSearch.test.ts](src/hopper/HopperRegexSearch.test.ts)
- [src/hopper/HopperRegexSearch.ts](src/hopper/HopperRegexSearch.ts)
- [src/hopper/HopperResponseStream.test.ts](src/hopper/HopperResponseStream.test.ts)
- [src/hopper/HopperResponseStream.ts](src/hopper/HopperResponseStream.ts)
- [src/ida/IdaProvider.test.ts](src/ida/IdaProvider.test.ts)
- [src/ida/IdaProvider.ts](src/ida/IdaProvider.ts)
- [src/native/metadata/MachoSliceSelection.ts](src/native/metadata/MachoSliceSelection.ts)
- [src/process/RegexMatcher.test.ts](src/process/RegexMatcher.test.ts)
- [src/process/RegexMatcher.ts](src/process/RegexMatcher.ts)
- [src/process/Utf8NdjsonLineBuffer.test.ts](src/process/Utf8NdjsonLineBuffer.test.ts)
- [src/process/Utf8NdjsonLineBuffer.ts](src/process/Utf8NdjsonLineBuffer.ts)
- [tests/acceptance/applications/hopperPublisherRejectionCli.test.ts](tests/acceptance/applications/hopperPublisherRejectionCli.test.ts)
- [tests/boundary/mcp/toolResult.test.ts](tests/boundary/mcp/toolResult.test.ts)
- [tests/boundary/process/regexMatcher.test.ts](tests/boundary/process/regexMatcher.test.ts)
- [tests/boundary/providers/hopper/bridgeLauncher.test.ts](tests/boundary/providers/hopper/bridgeLauncher.test.ts)
- [tests/boundary/providers/hopper/hopperClient.cleanup.test.ts](tests/boundary/providers/hopper/hopperClient.cleanup.test.ts)
- [tests/boundary/providers/hopper/hopperClient.cleanupRetry.test.ts](tests/boundary/providers/hopper/hopperClient.cleanupRetry.test.ts)
- [tests/boundary/providers/hopper/hopperClient.externalExit.test.ts](tests/boundary/providers/hopper/hopperClient.externalExit.test.ts)
- [tests/boundary/providers/hopper/hopperClient.fixture.ts](tests/boundary/providers/hopper/hopperClient.fixture.ts)
- [tests/boundary/providers/hopper/hopperClient.health.test.ts](tests/boundary/providers/hopper/hopperClient.health.test.ts)
- [tests/boundary/providers/hopper/hopperClient.helperFailure.test.ts](tests/boundary/providers/hopper/hopperClient.helperFailure.test.ts)
- [tests/boundary/providers/hopper/hopperClient.progress.test.ts](tests/boundary/providers/hopper/hopperClient.progress.test.ts)
- [tests/boundary/providers/hopper/hopperClient.protocol.test.ts](tests/boundary/providers/hopper/hopperClient.protocol.test.ts)
- [tests/boundary/providers/hopper/hopperClient.startupFailures.test.ts](tests/boundary/providers/hopper/hopperClient.startupFailures.test.ts)
- [tests/boundary/providers/hopper/hopperFileOffsetClose.test.ts](tests/boundary/providers/hopper/hopperFileOffsetClose.test.ts)
- [tests/boundary/providers/hopper/hopperRegexFailure.test.ts](tests/boundary/providers/hopper/hopperRegexFailure.test.ts)
- [tests/boundary/providers/native/artifactProvider.universalExtraction.test.ts](tests/boundary/providers/native/artifactProvider.universalExtraction.test.ts)
- [tests/boundary/setup/linuxHopperPublisherVerification.test.ts](tests/boundary/setup/linuxHopperPublisherVerification.test.ts)
- [tests/boundary/setup/macosHopperPublisherVerification.test.ts](tests/boundary/setup/macosHopperPublisherVerification.test.ts)
- [tests/fixtures/fakeHopper.mjs](tests/fixtures/fakeHopper.mjs)
- [tests/fixtures/hopperOrderlyShutdown.py](tests/fixtures/hopperOrderlyShutdown.py)
- [tests/process-global/hopperDownloadDeadline.test.ts](tests/process-global/hopperDownloadDeadline.test.ts)
- [tests/process-global/hopperDownloadHttpFailure.test.ts](tests/process-global/hopperDownloadHttpFailure.test.ts)
- [tests/process-global/hopperDownloadRedirect.test.ts](tests/process-global/hopperDownloadRedirect.test.ts)
- [tests/process-global/hopperRegexFailureCli.test.ts](tests/process-global/hopperRegexFailureCli.test.ts)

</details>



## Purpose and Scope

This page details the implementation of `HopperProvider` [src/hopper/HopperProvider.ts:57-136](), which integrates REA with Hopper Disassembler. It covers `HopperProvider` capability mapping, `BridgeLauncher` injection and bootstrap mechanisms [src/hopper/BridgeLauncher.ts:119-131](), the `HopperClient` Unix-socket NDJSON communication protocol [src/hopper/HopperClient.ts:135-180](), concurrent request queueing [src/hopper/HopperClient.ts:85-87](), incremental response streaming [src/hopper/HopperClient.ts:88-88](), Linux X11/private display setup, and the core Python bridge script `bridge/hopper_bridge.py` [bridge/hopper_bridge.py:1-183]().

Sources: [src/hopper/HopperProvider.ts:57-136](), [src/hopper/BridgeLauncher.ts:119-131](), [src/hopper/HopperClient.ts:85-180](), [bridge/hopper_bridge.py:1-183]()

---

## Hopper Provider and Capabilities

The `HopperProvider` class implements `AnalysisProviderCandidate` [src/hopper/HopperProvider.ts:57-57](). It exposes provider identity, capability descriptors, availability probes, and target support rules.

- **Identity**: Defined by `HOPPER_PROVIDER_IDENTITY` [src/hopper/HopperProvider.ts:54-54]().
- **Capabilities**: Provided via `hopperCapabilities()` [src/hopper/HopperProvider.ts:92-97]() covering navigation, decompilation, native function inspection, comments, bookmarks, and search.
- **Availability Probing**: `inspectAvailability()` checks if the configured `hopperLauncherPath` is executable on macOS or Linux hosts [src/hopper/HopperProvider.ts:99-136]().
- **Target Support**: `inspectTargetSupport()` validates executable and database targets, rejecting unsupported architectures or formats [src/hopper/HopperProvider.ts:138-177]().

Diagram: Hopper Provider Surface
```mermaid
graph TD
    HP["HopperProvider"] --> ID["identity() -> HOPPER_PROVIDER_IDENTITY"]
    HP --> CAP["capabilities() -> hopperCapabilities()"]
    HP --> AVAIL["inspectAvailability() -> ProviderAvailability"]
    HP --> SUP["inspectTargetSupport(target) -> ProviderTargetSupport"]
```
Sources: [src/hopper/HopperProvider.ts:57-177](), [src/hopper/HopperProviderMetadata.ts:1-1]()

---

## Bridge Launcher and Bootstrap Injection

Hopper lacks a resident background service API for external automation, so REA injects its own authenticated Python bridge script via Hopper's CLI startup options.

- **`BridgeLauncher`**: Abstracted by the `BridgeLauncher` interface [src/hopper/BridgeLauncher.ts:119-131]().
- **`HopperApplicationLauncher`**: Manages execution by writing session parameters (`REA_SOCKET`, `REA_TOKEN`, `REA_BRIDGE_MAX_REQUEST_BYTES`) and executing Hopper with python bootstrap arguments [src/hopper/BridgeLauncher.ts:133-159]().
- **Process Ownership**: REA owns the short-lived launcher helper's process group (`shutdownMode: "bridge-request"` or `"process-cleanup"`), distinguishing between owned helper processes and unowned external GUI instances [src/hopper/BridgeLauncher.ts:94-116]().

### Natural Language to Code Entity Mapping: Launch Subsystem

This diagram maps the conceptual launching actions to concrete TypeScript classes and functions.

Diagram: Launch Subsystem Mapping
```mermaid
graph TD
    LaunchConcept[""Bridge Launch Request""] --> HAL["HopperApplicationLauncher (src/hopper/BridgeLauncher.ts)"]
    HAL --> Lease["acquireHopperTargetLease (src/process/HopperLease.ts)"]
    HAL --> Display["selectLinuxPrivateDisplayStrategy (src/hopper/LinuxPrivateDisplayProbe.ts)"]
    HAL --> Spawn["spawnOwnedProviderProcess (src/process/ProviderProcess.ts)"]
    Spawn --> Helper["bootstrap.py / Hopper --python"]
```
Sources: [src/hopper/BridgeLauncher.ts:34-37](), [src/hopper/BridgeLauncher.ts:133-175](), [src/process/ProviderProcess.ts:28-31]()

---

## HopperClient Unix-Socket NDJSON Protocol

The `HopperClient` manages an authenticated NDJSON (Newline-Delimited JSON) session over a private Unix domain socket [src/hopper/HopperClient.ts:135-180]().

- **Session Initialization**: Creates a secure temporary runtime root directory, generates a random bearer token (`REA_TOKEN`), binds a Unix socket path (`REA_SOCKET`), and starts the bridge process [src/hopper/HopperClient.ts:1-7]().
- **Message Format**: Every request is a single JSON line containing an incrementing numeric `id`, a `method`, parameter objects, and the authentication `token` [src/hopper/HopperClient.ts:153-154]().
- **Payload Constraints**: Requests enforce payload size constraints (`REA_BRIDGE_MAX_REQUEST_BYTES`, defaulting to 16 MiB with strict lower and upper bounds) [bridge/hopper_bridge.py:18-31]().
- **Error Handling**: Rejects timed-out operations (`HopperTimeoutError`), protocol violations (`HopperProtocolError`), or unreachable process states (`HopperProcessError`) [src/hopper/HopperClient.ts:17-22]().

Diagram: HopperClient Socket Flow
```mermaid
graph TD
    Client["HopperClient.callTool()"] --> Q["HopperRequestQueue"]
    Q --> Write["Socket.write(NDJSON)"]
    Write --> Socket["Unix Domain Socket"]
    Socket --> Bridge["hopper_bridge.py _dispatch()"]
    Bridge --> SocketRes["Unix Domain Socket Response"]
    SocketRes --> Stream["HopperResponseStream"]
    Stream --> Resolve["HopperRequestQueue.resolve()"]
```
Sources: [src/hopper/HopperClient.ts:17-22](), [src/hopper/HopperClient.ts:135-180](), [bridge/hopper_bridge.py:18-31]()

---

## Request Queue and Response Stream

Because multiple asynchronous analysis operations can occur concurrently against Hopper, the client employs specialized queueing and streaming structures:

- **`HopperRequestQueue`**: Correlates outbound request IDs with pending JavaScript promises, managing timeouts and concurrency limits [src/hopper/HopperClient.ts:85-87]().
- **`HopperResponseStream`**: Accepts raw chunks from `Socket.on('data')`, buffers text across chunk boundaries, splits on newline characters (`\n`), and feeds parsed objects to the message dispatcher [src/hopper/HopperClient.ts:88-88]().

Sources: [src/hopper/HopperClient.ts:85-88](), [src/hopper/HopperRequestQueue.ts:1-1](), [src/hopper/HopperResponseStream.ts:1-1]()

---

## Linux X11 and Private Display Handling

On Linux hosts, running Hopper headless requires a valid X11 display context. 

- **`LinuxPrivateDisplayProbe`**: Inspects the host environment for available X11 socket directories (e.g., `/tmp/.X11-unix`) and selects an appropriate launch strategy [src/hopper/BridgeLauncher.ts:34-37]().
- **Virtual Framebuffer (`Xvfb`)**: Spawns an isolated `Xvfb` instance with custom `xauth` credentials when no active user display is available, ensuring automated CI or containerized environments can execute Hopper without desktop interference.

Sources: [src/hopper/BridgeLauncher.ts:34-37](), [tests/boundary/providers/hopper/hopperClient.startupFailures.test.ts:1-1]()

---

## Bridge Script Implementation (`bridge/hopper_bridge.py`)

The python bridge script (`bridge/hopper_bridge.py`) runs directly on Hopper's dedicated Python thread to avoid deadlocks in Hopper's internal UI/analysis engine [bridge/hopper_bridge.py:1-6]().

- **API Facade**: `HopperApiFacade` wraps Hopper's global `Document` provider safely [bridge/hopper_bridge.py:136-155]().
- **Session Binding**: `_session_document()` resolves and anchors observations and mutations to the exact target binary path specified [bridge/hopper_bridge.py:178-182]().
- **JSON Safety & Constraints**: Implements request ceiling validation via `_parse_bridge_max_request_bytes()` and projects Hopper-specific internal types into standard JSON primitives [bridge/hopper_bridge.py:51-72]().

### Natural Language to Code Entity Mapping: Python Bridge Core

Diagram: Python Bridge Core Mapping
```mermaid
graph TD
    ReqConcept[""Incoming NDJSON Request""] --> Dispatch["_dispatch() (bridge/hopper_bridge.py)"]
    Dispatch --> Auth["HMAC Token Verification"]
    Auth --> Session["_session_document() (bridge/hopper_bridge.py)"]
    Session --> Api["HopperApiFacade (bridge/hopper_bridge.py)"]
    Api --> Sdk["Hopper SDK Native Calls"]
```
Sources: [bridge/hopper_bridge.py:1-183]()

---

## Code Entity Mapping

The following table associates architectural concepts with their implementation symbols across the REA codebase.

| Architectural Concept | Python Code Entity | Node.js Code Entity |
| :--- | :--- | :--- |
| **Provider Initialization** | N/A | `HopperProvider` [src/hopper/HopperProvider.ts:57-136]() |
| **Bridge Process Spawning** | `bootstrap.py` | `HopperApplicationLauncher` [src/hopper/BridgeLauncher.ts:133-159]() |
| **Socket Protocol Client** | N/A | `HopperClient` [src/hopper/HopperClient.ts:135-180]() |
| **Request Correlation** | `_dispatch()` [bridge/hopper_bridge.py:1-6]() | `HopperRequestQueue` [src/hopper/HopperClient.ts:85-87]() |
| **Response Parsing** | N/A | `HopperResponseStream` [src/hopper/HopperClient.ts:88-88]() |
| **API Facade & Document Binding**| `HopperApiFacade` / `_session_document()` [bridge/hopper_bridge.py:136-182]() | N/A |

Sources: [src/hopper/HopperProvider.ts:57-136](), [src/hopper/BridgeLauncher.ts:133-159](), [src/hopper/HopperClient.ts:135-180](), [bridge/hopper_bridge.py:1-182]()

---

# Page: Ghidra Provider

# Ghidra Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/ghidra/ReaGhidraBridge.java](bridge/ghidra/ReaGhidraBridge.java)
- [docs/providers/ghidra-provider.md](docs/providers/ghidra-provider.md)
- [scripts/lib/real-ghidra-boundaries.mjs](scripts/lib/real-ghidra-boundaries.mjs)
- [scripts/lib/real-ghidra-namespace-annotations.mjs](scripts/lib/real-ghidra-namespace-annotations.mjs)
- [src/contracts/officialToolContracts.ts](src/contracts/officialToolContracts.ts)
- [src/ghidra/GhidraAnalysisProfile.ts](src/ghidra/GhidraAnalysisProfile.ts)
- [src/ghidra/GhidraClient.ts](src/ghidra/GhidraClient.ts)
- [src/ghidra/GhidraClientTypes.ts](src/ghidra/GhidraClientTypes.ts)
- [src/ghidra/GhidraDiagnostics.test.ts](src/ghidra/GhidraDiagnostics.test.ts)
- [src/ghidra/GhidraDiagnostics.ts](src/ghidra/GhidraDiagnostics.ts)
- [src/ghidra/GhidraDoctor.test.ts](src/ghidra/GhidraDoctor.test.ts)
- [src/ghidra/GhidraDoctor.ts](src/ghidra/GhidraDoctor.ts)
- [src/ghidra/GhidraFunctionValues.test.ts](src/ghidra/GhidraFunctionValues.test.ts)
- [src/ghidra/GhidraFunctionValues.ts](src/ghidra/GhidraFunctionValues.ts)
- [src/ghidra/GhidraInstallation.test.ts](src/ghidra/GhidraInstallation.test.ts)
- [src/ghidra/GhidraInstallation.ts](src/ghidra/GhidraInstallation.ts)
- [src/ghidra/GhidraInstallationPolicy.ts](src/ghidra/GhidraInstallationPolicy.ts)
- [src/ghidra/GhidraInventoryValues.test.ts](src/ghidra/GhidraInventoryValues.test.ts)
- [src/ghidra/GhidraInventoryValues.ts](src/ghidra/GhidraInventoryValues.ts)
- [src/ghidra/GhidraJavaLaunch.ts](src/ghidra/GhidraJavaLaunch.ts)
- [src/ghidra/GhidraJavaProperties.ts](src/ghidra/GhidraJavaProperties.ts)
- [src/ghidra/GhidraLauncher.ts](src/ghidra/GhidraLauncher.ts)
- [src/ghidra/GhidraProvider.behavior.test.ts](src/ghidra/GhidraProvider.behavior.test.ts)
- [src/ghidra/GhidraProvider.ts](src/ghidra/GhidraProvider.ts)
- [src/ghidra/GhidraProviderCapabilities.ts](src/ghidra/GhidraProviderCapabilities.ts)
- [src/ghidra/GhidraProviderClient.ts](src/ghidra/GhidraProviderClient.ts)
- [src/ghidra/GhidraPspExtension.ts](src/ghidra/GhidraPspExtension.ts)
- [src/ghidra/GhidraPspProfile.ts](src/ghidra/GhidraPspProfile.ts)
- [src/ghidra/GhidraRawProfileDigest.test.ts](src/ghidra/GhidraRawProfileDigest.test.ts)
- [src/ghidra/GhidraSnapshotCache.test.ts](src/ghidra/GhidraSnapshotCache.test.ts)
- [src/ghidra/GhidraTemporaryDirectory.test.ts](src/ghidra/GhidraTemporaryDirectory.test.ts)
- [src/ghidra/GhidraTemporaryDirectory.ts](src/ghidra/GhidraTemporaryDirectory.ts)
- [src/process/ProviderProcess.ts](src/process/ProviderProcess.ts)
- [src/process/ProviderProcessOutput.test.ts](src/process/ProviderProcessOutput.test.ts)
- [tests/boundary/filesystem/ghidraJavaProbe.test.ts](tests/boundary/filesystem/ghidraJavaProbe.test.ts)
- [tests/boundary/filesystem/ghidraPspExtension.test.ts](tests/boundary/filesystem/ghidraPspExtension.test.ts)
- [tests/boundary/mcp/ghidraEvidenceMcp.test.ts](tests/boundary/mcp/ghidraEvidenceMcp.test.ts)
- [tests/boundary/mcp/ghidraInventoryMcp.test.ts](tests/boundary/mcp/ghidraInventoryMcp.test.ts)
- [tests/boundary/mcp/ghidraMcpHarness.ts](tests/boundary/mcp/ghidraMcpHarness.ts)
- [tests/boundary/providers/ghidra/ghidraClient.fixture.ts](tests/boundary/providers/ghidra/ghidraClient.fixture.ts)
- [tests/boundary/providers/ghidra/ghidraClient.test.ts](tests/boundary/providers/ghidra/ghidraClient.test.ts)
- [tests/boundary/providers/ghidra/ghidraJavaLaunch.test.ts](tests/boundary/providers/ghidra/ghidraJavaLaunch.test.ts)
- [tests/boundary/providers/ghidra/ghidraLauncher.test.ts](tests/boundary/providers/ghidra/ghidraLauncher.test.ts)
- [tests/conformance/ghidra/namespaces.c](tests/conformance/ghidra/namespaces.c)
- [tests/fixtures/fakeGhidra.mjs](tests/fixtures/fakeGhidra.mjs)

</details>



The Ghidra Provider integrates Ghidra as a headless analysis backend for REA [docs/ghidra-provider.md:1-6](). This page details the architecture, implementation, and data flow for launching Ghidra, communicating with it via a Java bridge, and leveraging its capabilities within REA. It covers the `GhidraHeadlessLauncher` for headless execution (`[src/ghidra/GhidraLauncher.ts:106-115]()`), the Java bridge implementation (`[bridge/ghidra/ReaGhidraBridge.java:119-119]()`), socket-based transport and response buffering (`[src/ghidra/GhidraClient.ts:112-117](), [src/ghidra/GhidraClient.ts:146-171]()`), installation and doctor probes (`[src/ghidra/GhidraInstallation.ts:168-177]()`), MIPS/PSP profiles (`[src/ghidra/GhidraAnalysisProfile.ts:136-145](), [src/ghidra/GhidraPspProfile.ts:43-45]()`), NativeAOT extensions (`[src/ghidra/extensions/GhidraExtensions.ts:143-152]()`), and considerations for packaged Ghidra on Windows (`[src/windows/WindowsNativeLoader.ts:1-20]()`).

Sources: [docs/ghidra-provider.md:1-6](), [src/ghidra/GhidraLauncher.ts:106-115](), [bridge/ghidra/ReaGhidraBridge.java:119-119](), [src/ghidra/GhidraClient.ts:112-117](), [src/ghidra/GhidraClient.ts:146-171](), [src/ghidra/GhidraInstallation.ts:168-177](), [src/ghidra/GhidraAnalysisProfile.ts:136-145](), [src/ghidra/GhidraPspProfile.ts:43-45](), [src/ghidra/extensions/GhidraExtensions.ts:143-152]()

## Ghidra Headless Launch and Installation Probes

The `GhidraHeadlessLauncher` class [src/ghidra/GhidraLauncher.ts:106-115]() is responsible for initiating a headless Ghidra analysis session. It orchestrates the creation of a private runtime environment, prepares session-specific configuration, and executes Ghidra's `analyzeHeadless` script. Prior to launching, `inspectGhidraInstallation` [src/ghidra/GhidraInstallation.ts:168-177]() validates the installation directory, application properties, and compatible Java runtime requirements (`GhidraInstallationInspection`) [src/ghidra/GhidraInstallation.ts:179-187]().

### Launch Process

1. **Runtime Environment Setup**: A private runtime directory is created for each Ghidra session [src/ghidra/GhidraLauncher.ts:72-83](). This directory contains all necessary files for the session, including project files, logs, and the session descriptor.
2. **Extension Snapshotting**: Configured Ghidra extensions are snapshotted into the runtime directory via `snapshotGhidraExtensions` [src/ghidra/GhidraLauncher.ts:63-65]().
3. **Session Descriptor**: A JSON descriptor file is written containing critical session parameters such as `transport`, `endpoint_path`, `token`, `run_id`, `target_sha256`, `provider_version`, and `profile_digest` [src/ghidra/GhidraLauncher.ts:72-83]().
4. **Headless Arguments Construction**: Arguments are constructed for `analyzeHeadless`, pointing to `ReaGhidraBridge.java` and handling loader/processor options [tests/boundary/providers/ghidra/ghidraLauncher.test.ts:98-120]().
5. **Process Spawning**: `spawnOwnedProviderProcess` [src/ghidra/GhidraLauncher.ts:52-55]() launches Ghidra as an owned process with an isolated environment (`JAVA_HOME`, `HOME`, `TMPDIR`, `XDG_*`) [tests/boundary/providers/ghidra/ghidraLauncher.test.ts:53-86]().

Diagram: Ghidra Launch Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        A[GhidraProvider.resolveAnalysisProfile] --> B[GhidraHeadlessLauncher.launch]
        B --> C[spawnOwnedProviderProcess]
        C --> D[ReaGhidraBridge.main]
    end
    subgraph "Natural Language Space"
        E["Verify Installation & Java"] --> F["Build Ephemeral Runtime"]
        F --> G["Execute analyzeHeadless"]
        G --> H["Serve JSON-RPC over Socket"]
    end
```
Sources: [src/ghidra/GhidraLauncher.ts:52-83](), [src/ghidra/GhidraInstallation.ts:168-187](), [tests/boundary/providers/ghidra/ghidraLauncher.test.ts:53-120]()

## Java Bridge (`bridge/ghidra/*.java`)

The core of the Ghidra integration is the Java bridge, implemented primarily in `ReaGhidraBridge.java` [bridge/ghidra/ReaGhidraBridge.java:119-119](). This script runs within the headless Ghidra instance and acts as a server communicating with the REA client.

### Bridge Initialization and Protocol

1. **Argument Parsing & Descriptor Reading**: The bridge receives the session descriptor path as an argument, reads socket endpoint details, token authentication secrets, and validates constraints [bridge/ghidra/ReaGhidraBridge.java:128-136]().
2. **Request Handling Loop**: The server binds to a Unix domain socket or TCP loopback socket, accepting JSON requests structured with `id`, `token`, `method`, and `params` [bridge/ghidra/ReaGhidraBridge.java:137-142]().
3. **Method Dispatch**: Methods are dispatched to inventory builders, procedure analyzers (`analyze_function`), decompiler interfaces (`DecompInterface`), and memory read/annotation managers [bridge/ghidra/ReaGhidraBridge.java:143-176]().

Sources: [bridge/ghidra/ReaGhidraBridge.java:119-176]()

## Socket Transport and Response Buffering

Communication between the REA client (`GhidraClient`) and the Ghidra Java bridge occurs over sockets designed for robustness and fragment reassembly.

### Transport Mechanisms

1. **Unix Domain Sockets**: Used on POSIX hosts (Linux, macOS) for high-performance IPC [src/ghidra/GhidraTransport.ts:10-15]().
2. **Authenticated Loopback TCP**: Used on Windows or fallback environments utilizing `127.0.0.1` with bearer tokens [src/ghidra/GhidraTransport.ts:10-15]().

### Buffering and Flow

The `GhidraSocketConnection` accumulates incoming TCP chunks into an internal buffer, splitting lines by newline characters (`\n`) to parse complete JSON messages and handle fragmented payloads without dropping frames [tests/boundary/providers/ghidra/ghidraClient.test.ts:161-191]().

Diagram: Ghidra Socket Transport Sequence
```mermaid
sequenceDiagram
    participant C as GhidraClient
    participant S as GhidraSocketConnection
    participant B as ReaGhidraBridge.java

    C->>B: "Connect Socket (Unix/TCP)"
    loop Request-Response
        C->>B: "Send JSON Request (id, token, method, params)"
        B->>B: "Validate Token & Invoke API"
        B-->>C: "Send JSON Response (Newline Terminated)"
        S->>S: "Accumulate Chunks & Extract Line"
    end
    C->>B: "Shutdown Request"
    B->>Ghidra: "Close Project & Exit"
```
Sources: [src/ghidra/GhidraTransport.ts:10-15](), [src/ghidra/GhidraClient.ts:112-117](), [tests/boundary/providers/ghidra/ghidraClient.test.ts:161-191]()

## MIPS, PSP Profiles, and Target Admission

The Ghidra provider implements rigorous target admission and profile resolution to pin specific architectures, ABIs, and loaders before analysis.

### Processor Overrides and MIPS/PSP Handling

* `resolveGhidraAnalysisProfile` inspects binary targets and applies version-bound semantics [src/ghidra/GhidraAnalysisProfile.ts:136-145]().
* `ghidraPinnedLanguage` commits architectural lanes like MIPS, RISC-V, or PowerPC overrides [src/ghidra/GhidraAnalysisProfile.ts:85-90]().
* PSP (PlayStation Portable) targets are identified via `isGhidraPspTarget` [src/ghidra/GhidraPspProfile.ts:43-45]() and bound to the Allegrex processor profile with dedicated extension validation (`resolveGhidraPspExtension`) [src/ghidra/GhidraPspProfile.ts:46-46]().

Diagram: Profile Resolution Architecture
```mermaid
graph TD
    subgraph "Code Entity Space"
        A[resolveGhidraAnalysisProfile] --> B[BinaryTarget.format]
        B -->|raw-binary| C[ghidraRawBinaryLanguage]
        B -->|executable| D{isGhidraPspTarget}
        D -->|yes| E[resolveGhidraPspExtension]
        D -->|no| F[ghidraPinnedLanguage]
    end
    subgraph "Natural Language Space"
        G["Check Target Properties"] --> H["Admit Raw or Executable Profile"]
        H --> I["Pin Architecture & Processor Spec"]
    end
```
Sources: [src/ghidra/GhidraAnalysisProfile.ts:85-145](), [src/ghidra/GhidraPspProfile.ts:43-46]()

## Provider Capabilities and Annotations

The `GhidraProvider` declares supported operations through capabilities (`CAPABILITIES`) [bridge/ghidra/ReaGhidraBridge.java:143-176]() and handles metadata mutation via `annotate_native_function` [src/contracts/officialToolContracts.ts:55-59]().

### Capabilities & Limitations
* Operations include procedure inspection, pseudocode generation, xrefs, and byte searches [bridge/ghidra/ReaGhidraBridge.java:143-176]().
* Metadata edits (renaming functions, adding comments, defining signatures) use Ghidra's `USER_DEFINED` source and are ephemeral to the session [bridge/ghidra/ReaGhidraBridge.java:144-146]().

Sources: [src/contracts/officialToolContracts.ts:55-59](), [bridge/ghidra/ReaGhidraBridge.java:143-176]()

## NativeAOT Extensions

REA extends Ghidra's headless analysis with custom Java extensions packaged as JARs to extract metadata from complex managed-to-native boundaries like .NET NativeAOT binaries [src/ghidra/extensions/GhidraExtensions.ts:143-152]().

### Extension Lifecycle
1. **Discovery & Snapshotting**: Extensions are discovered and snapshotted into the runtime project folder during launch [src/ghidra/GhidraLauncher.ts:63-65]().
2. **Bridge Loading**: `ReaGhidraBridge` instantiates and invokes extension routines to parse specialized NativeAOT metadata tables [bridge/ghidra/ReaGhidraBridge.java:128-176]().

Sources: [src/ghidra/extensions/GhidraExtensions.ts:143-152](), [src/ghidra/GhidraLauncher.ts:63-65](), [bridge/ghidra/ReaGhidraBridge.java:128-176]()

## Windows Packaged Ghidra

Running Ghidra on Windows requires native isolation enforcement to guarantee safe process ownership and filesystem protection.

### Windows Native Authority
* `WindowsNativeLoader` leverages native addons to manage Windows Job Objects, process tree termination, and strict DACLs on session temp directories [src/windows/WindowsNativeLoader.ts:1-20]().
* Verification scripts validate packaged installations, headless batch execution (`analyzeHeadless.bat`), Java runtimes, and loopback socket communication under non-elevated user accounts [scripts/verify-packaged-ghidra-windows.mjs:1-78]().

Sources: [src/windows/WindowsNativeLoader.ts:1-20](), [scripts/verify-packaged-ghidra-windows.mjs:1-78]()

---

# Page: Apple / Native macOS Provider

# Apple / Native macOS Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/verify/apple/dispatch.mjs](scripts/verify/apple/dispatch.mjs)
- [src/application/AppBundleExecutable.test.ts](src/application/AppBundleExecutable.test.ts)
- [src/artifacts/ArtifactTraversalObservation.ts](src/artifacts/ArtifactTraversalObservation.ts)
- [src/artifacts/MachOSliceArchitecture.test.ts](src/artifacts/MachOSliceArchitecture.test.ts)
- [src/artifacts/apple/AppleAssetCatalogAnalysis.test.ts](src/artifacts/apple/AppleAssetCatalogAnalysis.test.ts)
- [src/artifacts/apple/AppleAssetCatalogAnalysis.ts](src/artifacts/apple/AppleAssetCatalogAnalysis.ts)
- [src/artifacts/apple/DylibResolutionReader.ts](src/artifacts/apple/DylibResolutionReader.ts)
- [src/artifacts/apple/InterfaceBuilderAnalysis.ts](src/artifacts/apple/InterfaceBuilderAnalysis.ts)
- [src/artifacts/apple/InterfaceBuilderFinalization.test.ts](src/artifacts/apple/InterfaceBuilderFinalization.test.ts)
- [src/artifacts/apple/KeyedArchiveReader.ts](src/artifacts/apple/KeyedArchiveReader.ts)
- [src/artifacts/apple/MachoImage.fixture.ts](src/artifacts/apple/MachoImage.fixture.ts)
- [src/artifacts/apple/MachoLoadCommandReader.test.ts](src/artifacts/apple/MachoLoadCommandReader.test.ts)
- [src/artifacts/apple/MachoLoadCommandReader.ts](src/artifacts/apple/MachoLoadCommandReader.ts)
- [src/artifacts/apple/NibArchive.fixture.ts](src/artifacts/apple/NibArchive.fixture.ts)
- [src/artifacts/apple/NibArchive.test.ts](src/artifacts/apple/NibArchive.test.ts)
- [src/artifacts/apple/NibArchive.ts](src/artifacts/apple/NibArchive.ts)
- [src/artifacts/apple/NibViewHierarchy.test.ts](src/artifacts/apple/NibViewHierarchy.test.ts)
- [src/artifacts/apple/NibViewHierarchy.ts](src/artifacts/apple/NibViewHierarchy.ts)
- [src/artifacts/apple/machoContainer.test.ts](src/artifacts/apple/machoContainer.test.ts)
- [src/domain/apple/appleAssetCatalog.test.ts](src/domain/apple/appleAssetCatalog.test.ts)
- [src/domain/apple/appleAssetCatalog.ts](src/domain/apple/appleAssetCatalog.ts)
- [src/domain/apple/dyldPaths.ts](src/domain/apple/dyldPaths.ts)
- [src/domain/apple/dylibResolution.test.ts](src/domain/apple/dylibResolution.test.ts)
- [src/domain/apple/dylibResolution.ts](src/domain/apple/dylibResolution.ts)
- [src/domain/apple/dylibResolutionFindings.ts](src/domain/apple/dylibResolutionFindings.ts)
- [src/domain/apple/interfaceBuilderGraph.test.ts](src/domain/apple/interfaceBuilderGraph.test.ts)
- [src/domain/apple/interfaceBuilderGraph.ts](src/domain/apple/interfaceBuilderGraph.ts)
- [src/domain/apple/interfaceBuilderKeyedArchive.test.ts](src/domain/apple/interfaceBuilderKeyedArchive.test.ts)
- [src/domain/apple/interfaceBuilderKeyedArchive.ts](src/domain/apple/interfaceBuilderKeyedArchive.ts)
- [src/domain/apple/jvmClassFile.ts](src/domain/apple/jvmClassFile.ts)
- [src/domain/apple/keyedArchive.test.ts](src/domain/apple/keyedArchive.test.ts)
- [src/domain/apple/keyedArchive.ts](src/domain/apple/keyedArchive.ts)
- [src/domain/apple/machoContainer.ts](src/domain/apple/machoContainer.ts)
- [src/domain/apple/machoDylibCommand.ts](src/domain/apple/machoDylibCommand.ts)
- [src/domain/apple/machoLoadCommands.test.ts](src/domain/apple/machoLoadCommands.test.ts)
- [src/domain/apple/machoLoadCommands.ts](src/domain/apple/machoLoadCommands.ts)
- [src/domain/apple/plistNumbers.ts](src/domain/apple/plistNumbers.ts)
- [src/domain/apple/plistValue.test.ts](src/domain/apple/plistValue.test.ts)
- [src/domain/apple/plistValue.ts](src/domain/apple/plistValue.ts)
- [src/domain/propertyListKeys.test.ts](src/domain/propertyListKeys.test.ts)
- [src/domain/propertyListKeys.ts](src/domain/propertyListKeys.ts)
- [src/domain/propertyListXml.test.ts](src/domain/propertyListXml.test.ts)
- [src/domain/propertyListXml.ts](src/domain/propertyListXml.ts)
- [src/domain/propertyListXmlData.test.ts](src/domain/propertyListXmlData.test.ts)
- [src/domain/propertyListXmlData.ts](src/domain/propertyListXmlData.ts)
- [src/filesystem/readFileHandleRange.ts](src/filesystem/readFileHandleRange.ts)
- [src/native/AppleDispatchCoverage.ts](src/native/AppleDispatchCoverage.ts)
- [src/native/AppleDispatchMetadata.test.ts](src/native/AppleDispatchMetadata.test.ts)
- [src/native/AppleDispatchMetadata.ts](src/native/AppleDispatchMetadata.ts)
- [src/native/AppleMachoFixups.test.ts](src/native/AppleMachoFixups.test.ts)
- [src/native/AppleMachoFixups.ts](src/native/AppleMachoFixups.ts)
- [src/native/AppleMachoNames.ts](src/native/AppleMachoNames.ts)
- [src/native/AppleMachoSelection.test.ts](src/native/AppleMachoSelection.test.ts)
- [src/native/AppleMachoSelection.ts](src/native/AppleMachoSelection.ts)
- [src/native/AppleObjcCategories.ts](src/native/AppleObjcCategories.ts)
- [src/native/AppleObjcClassImportBindings.test.ts](src/native/AppleObjcClassImportBindings.test.ts)
- [src/native/AppleObjcClassImportBindings.ts](src/native/AppleObjcClassImportBindings.ts)
- [src/native/AppleObjcDispatchFacets.ts](src/native/AppleObjcDispatchFacets.ts)
- [src/native/AppleObjcProperties.ts](src/native/AppleObjcProperties.ts)
- [src/native/AppleObjcProtocols.ts](src/native/AppleObjcProtocols.ts)
- [src/native/AppleSwiftDispatchFacets.ts](src/native/AppleSwiftDispatchFacets.ts)
- [src/native/AppleSwiftRelativePointer.test.ts](src/native/AppleSwiftRelativePointer.test.ts)
- [src/native/AppleSwiftVtables.test.ts](src/native/AppleSwiftVtables.test.ts)
- [src/native/AppleSwiftVtables.ts](src/native/AppleSwiftVtables.ts)
- [src/native/CommandRunner.ts](src/native/CommandRunner.ts)
- [src/native/MachoArchitectureSelection.ts](src/native/MachoArchitectureSelection.ts)
- [src/native/NativeCallObservation.test.ts](src/native/NativeCallObservation.test.ts)
- [src/native/NativeCallTarget.ts](src/native/NativeCallTarget.ts)
- [src/native/NativeMacOSProvider.ts](src/native/NativeMacOSProvider.ts)
- [src/native/NativeMachoCommandDiagnostics.ts](src/native/NativeMachoCommandDiagnostics.ts)
- [src/native/NativeMachoInspection.test.ts](src/native/NativeMachoInspection.test.ts)
- [src/native/NativeMachoInspection.ts](src/native/NativeMachoInspection.ts)
- [src/native/NativeMachoOperand.test.ts](src/native/NativeMachoOperand.test.ts)
- [src/native/NativeMachoVtoolRefusal.test.ts](src/native/NativeMachoVtoolRefusal.test.ts)
- [src/native/NativePlistSource.ts](src/native/NativePlistSource.ts)
- [src/native/SignatureTargetBinding.test.ts](src/native/SignatureTargetBinding.test.ts)
- [src/native/SignatureTargetBinding.ts](src/native/SignatureTargetBinding.ts)
- [src/native/metadata/MachoImage.ts](src/native/metadata/MachoImage.ts)
- [src/native/parsers/codesign.ts](src/native/parsers/codesign.ts)
- [src/native/parsers/dyldInfo.ts](src/native/parsers/dyldInfo.ts)
- [src/native/parsers/machoUuid.ts](src/native/parsers/machoUuid.ts)
- [src/native/parsers/plist.test.ts](src/native/parsers/plist.test.ts)
- [src/native/parsers/plist.ts](src/native/parsers/plist.ts)
- [src/process/LinuxResourceLimits.test.ts](src/process/LinuxResourceLimits.test.ts)
- [src/process/LinuxResourceLimits.ts](src/process/LinuxResourceLimits.ts)
- [src/process/OwnedCommand.ts](src/process/OwnedCommand.ts)
- [tests/acceptance/applications/appleBundleTraversalCoverage.test.ts](tests/acceptance/applications/appleBundleTraversalCoverage.test.ts)
- [tests/acceptance/applications/assetCatalogResourceKeys.test.ts](tests/acceptance/applications/assetCatalogResourceKeys.test.ts)
- [tests/acceptance/applications/interfaceBuilderClassNameIdentity.test.ts](tests/acceptance/applications/interfaceBuilderClassNameIdentity.test.ts)
- [tests/acceptance/applications/interfaceBuilderNibRelationships.test.ts](tests/acceptance/applications/interfaceBuilderNibRelationships.test.ts)
- [tests/acceptance/applications/interfaceBuilderUIKitKeyedArchive.test.ts](tests/acceptance/applications/interfaceBuilderUIKitKeyedArchive.test.ts)
- [tests/acceptance/applications/jvmAdmissionIdentity.test.ts](tests/acceptance/applications/jvmAdmissionIdentity.test.ts)
- [tests/acceptance/applications/keyedArchiveScalarKinds.test.ts](tests/acceptance/applications/keyedArchiveScalarKinds.test.ts)
- [tests/acceptance/applications/keyedArchiveXmlNumbers.test.ts](tests/acceptance/applications/keyedArchiveXmlNumbers.test.ts)
- [tests/acceptance/applications/nativePlistNesting.test.ts](tests/acceptance/applications/nativePlistNesting.test.ts)
- [tests/acceptance/applications/nibFieldIdentity.test.ts](tests/acceptance/applications/nibFieldIdentity.test.ts)
- [tests/acceptance/machoSelectedSliceCli.test.ts](tests/acceptance/machoSelectedSliceCli.test.ts)
- [tests/acceptance/nativeMachoParenthesizedCli.test.ts](tests/acceptance/nativeMachoParenthesizedCli.test.ts)
- [tests/boundary/cli/dylibResolutionCli.test.ts](tests/boundary/cli/dylibResolutionCli.test.ts)
- [tests/boundary/cli/nativeDispatchPropertyAttributes.test.ts](tests/boundary/cli/nativeDispatchPropertyAttributes.test.ts)
- [tests/boundary/cli/nativeMachoEncryptionCli.test.ts](tests/boundary/cli/nativeMachoEncryptionCli.test.ts)
- [tests/boundary/cli/nativeMachoMissingUuidCli.test.ts](tests/boundary/cli/nativeMachoMissingUuidCli.test.ts)
- [tests/boundary/cli/nativePlistCli.test.ts](tests/boundary/cli/nativePlistCli.test.ts)
- [tests/boundary/cli/nativePlistSelectionFailureCli.test.ts](tests/boundary/cli/nativePlistSelectionFailureCli.test.ts)
- [tests/boundary/cli/nativeSignatureCli.test.ts](tests/boundary/cli/nativeSignatureCli.test.ts)
- [tests/boundary/filesystem/interfaceBuilderBundle.test.ts](tests/boundary/filesystem/interfaceBuilderBundle.test.ts)
- [tests/boundary/filesystem/keyedArchiveScalarStructure.test.ts](tests/boundary/filesystem/keyedArchiveScalarStructure.test.ts)
- [tests/boundary/filesystem/keyedArchiveSelection.test.ts](tests/boundary/filesystem/keyedArchiveSelection.test.ts)
- [tests/boundary/filesystem/machoCommandAdmission.test.ts](tests/boundary/filesystem/machoCommandAdmission.test.ts)
- [tests/boundary/filesystem/nibNativeHierarchy.test.ts](tests/boundary/filesystem/nibNativeHierarchy.test.ts)
- [tests/boundary/filesystem/peLoadConfig.test.ts](tests/boundary/filesystem/peLoadConfig.test.ts)
- [tests/boundary/filesystem/qwenClientConfiguration.test.ts](tests/boundary/filesystem/qwenClientConfiguration.test.ts)
- [tests/boundary/filesystem/readFileHandleRange.test.ts](tests/boundary/filesystem/readFileHandleRange.test.ts)
- [tests/boundary/mcp/dylibResolutionMcp.test.ts](tests/boundary/mcp/dylibResolutionMcp.test.ts)
- [tests/boundary/mcp/nativePlistDiagnosticsMcp.test.ts](tests/boundary/mcp/nativePlistDiagnosticsMcp.test.ts)
- [tests/boundary/mcp/nativeSignatureTargetBindingMcp.test.ts](tests/boundary/mcp/nativeSignatureTargetBindingMcp.test.ts)
- [tests/boundary/process/ownedCommand.test.ts](tests/boundary/process/ownedCommand.test.ts)
- [tests/boundary/process/ownedCommandCancellation.test.ts](tests/boundary/process/ownedCommandCancellation.test.ts)
- [tests/boundary/providers/native/lldbLauncherBoundary.test.ts](tests/boundary/providers/native/lldbLauncherBoundary.test.ts)
- [tests/boundary/providers/native/nativeCallTargetCleanup.test.ts](tests/boundary/providers/native/nativeCallTargetCleanup.test.ts)
- [tests/boundary/providers/native/nativeCommandResolver.test.ts](tests/boundary/providers/native/nativeCommandResolver.test.ts)
- [tests/boundary/providers/native/nativeCommandTermination.test.ts](tests/boundary/providers/native/nativeCommandTermination.test.ts)
- [tests/boundary/providers/native/nativeDispatchFormatFailures.test.ts](tests/boundary/providers/native/nativeDispatchFormatFailures.test.ts)
- [tests/boundary/providers/native/nativeInventory.golden.test.ts](tests/boundary/providers/native/nativeInventory.golden.test.ts)
- [tests/boundary/providers/native/nativeMachoEncryptionBinding.test.ts](tests/boundary/providers/native/nativeMachoEncryptionBinding.test.ts)
- [tests/boundary/providers/native/nativeMachoUuidlessInspection.test.ts](tests/boundary/providers/native/nativeMachoUuidlessInspection.test.ts)
- [tests/boundary/providers/native/nativePlistBinarySource.test.ts](tests/boundary/providers/native/nativePlistBinarySource.test.ts)
- [tests/boundary/providers/native/nativePlistDiagnostics.test.ts](tests/boundary/providers/native/nativePlistDiagnostics.test.ts)
- [tests/boundary/providers/native/nativePlistFileCleanup.test.ts](tests/boundary/providers/native/nativePlistFileCleanup.test.ts)
- [tests/boundary/providers/native/nativePlistSelection.test.ts](tests/boundary/providers/native/nativePlistSelection.test.ts)
- [tests/boundary/providers/native/nativePlistTextSource.test.ts](tests/boundary/providers/native/nativePlistTextSource.test.ts)
- [tests/boundary/providers/native/nativeProvider.test.ts](tests/boundary/providers/native/nativeProvider.test.ts)
- [tests/boundary/providers/native/nativeSelectedArchitecture.test.ts](tests/boundary/providers/native/nativeSelectedArchitecture.test.ts)
- [tests/boundary/providers/native/nativeSignatureTargetBinding.test.ts](tests/boundary/providers/native/nativeSignatureTargetBinding.test.ts)
- [tests/boundary/providers/native/plistSourceFormat.test.ts](tests/boundary/providers/native/plistSourceFormat.test.ts)
- [tests/conformance/native/keyed-archive-hierarchy.swift](tests/conformance/native/keyed-archive-hierarchy.swift)
- [tests/fixtures/interfaceBuilderMalformedUid.ts](tests/fixtures/interfaceBuilderMalformedUid.ts)
- [tests/fixtures/native-macos/dyld-inventory/README.md](tests/fixtures/native-macos/dyld-inventory/README.md)
- [tests/fixtures/native-macos/dyld-inventory/renamed-reexports.txt](tests/fixtures/native-macos/dyld-inventory/renamed-reexports.txt)
- [tests/fixtures/native-macos/dyld-inventory/stripped-swift-exports.txt](tests/fixtures/native-macos/dyld-inventory/stripped-swift-exports.txt)
- [tests/fixtures/native-macos/dyld-inventory/stripped-swift-nm.txt](tests/fixtures/native-macos/dyld-inventory/stripped-swift-nm.txt)
- [tests/fixtures/nativeCommands.ts](tests/fixtures/nativeCommands.ts)
- [tests/fixtures/objcRecordBudgetMacho.ts](tests/fixtures/objcRecordBudgetMacho.ts)
- [tests/process-global/darwinCompilerCleanup.test.ts](tests/process-global/darwinCompilerCleanup.test.ts)
- [tests/process-global/dylibDirectoryLifecycle.test.ts](tests/process-global/dylibDirectoryLifecycle.test.ts)
- [tests/process-global/shortFileReads.test.ts](tests/process-global/shortFileReads.test.ts)

</details>



The Native macOS Provider (`NativeMacOSProvider`) is responsible for interacting with macOS-specific tools and APIs to extract detailed information from Apple binaries and applications. This includes parsing Mach-O executables, decoding Apple-specific metadata (Objective-C and Swift dispatch information), analyzing Interface Builder archives, resolving dynamic libraries, and observing native UI elements. It leverages command-line utilities like `xcrun`, `otool`, `codesign`, and `plutil`, alongside custom high-performance parsers for their output formats [src/native/NativeMacOSProvider.ts:180-186]().

Sources:
- [src/native/NativeMacOSProvider.ts:180-186]()
- [src/artifacts/apple/InterfaceBuilderAnalysis.ts:89-94]()
- [src/artifacts/apple/MachoLoadCommandReader.ts:144-147]()

## NativeMacOSProvider and XcrunCommandRunner

The `NativeMacOSProvider` class [src/native/NativeMacOSProvider.ts:180-186]() serves as the entry point for macOS-specific analysis. It initializes an `XcrunCommandRunner` [src/native/CommandRunner.ts:116-121]() to execute command-line tools under a snapshotted environment [src/native/NativeMacOSProvider.ts:23-23](). The provider exposes capabilities defined in metadata and creates analysis clients for specific binary targets [src/native/NativeMacOSProvider.ts:25-27]().

The `XcrunCommandRunner` handles tool resolution via `xcrun`, process execution, and capturing standard output and error streams while enforcing output budget limits and timeouts [src/native/CommandRunner.ts:114-121]().

Title: Natural Language Space to Code Entity Space - Native macOS Execution Flow
```mermaid
graph TD
    Provider["NativeMacOSProvider(src/native/NativeMacOSProvider.ts)"] -->|createClient| Client["AnalysisClient(src/application/AnalysisProvider.ts)"]
    Client -->|execute| Router["execute(operation, parameters)"]
    Router -->|inspect_macho| Macho["inspectNativeMacho(src/native/NativeMachoInspection.ts)"]
    Router -->|inspect_plist| Plist["parsePlistXml / parsePlistJson(src/native/parsers/plist.ts)"]
    Router -->|inspect_native_dispatch_metadata| Metadata["inspectAppleDispatchMetadata(src/native/AppleDispatchMetadata.ts)"]
    Router -->|trace_dylib_resolution| Dylib["traceDylibResolution(src/artifacts/apple/DylibResolutionReader.ts)"]
    Macho --> Runner["XcrunCommandRunner(src/native/CommandRunner.ts)"]
    Runner -->|xcrun otool/codesign/lipo| Tools["macOS CLI Toolchain"]
```

**Key Functions/Classes:**
- `NativeMacOSProvider` [src/native/NativeMacOSProvider.ts:180-186](): Main provider class implementing `AnalysisProvider`.
- `XcrunCommandRunner` [src/native/CommandRunner.ts:116-121](): Executes Xcode toolchain commands with safety boundaries and output size limits.

Sources:
- [src/native/NativeMacOSProvider.ts:180-186]()
- [src/native/CommandRunner.ts:114-121]()

## Mach-O Inspection (`inspect_macho`)

The `inspect_macho` operation provides comprehensive analysis of Mach-O binaries, orchestrating tool invocations and normalizing output structures.

**Data Flow:**
1. `NativeMacOSClient` delegates `inspect_macho` to `inspectNativeMacho` [src/native/NativeMachoInspection.ts:114-116]().
2. Discovery commands (`lipo -detailed_info`) identify architecture slices and validate compatibility [src/native/NativeMachoInspection.ts:92-92, 118-127]().
3. Slice-specific commands execute concurrently against the target slice [src/native/NativeMachoInspection.ts:154-174]().
4. Parsers like `parseLipoCapture` [src/native/parsers/lipo.ts:129-134]() process raw layout data into structured segments, exports, imports, and symbol tables [src/native/NativeMachoInspection.ts:129-135]().

Title: Code Entity Bridge - Mach-O Inspection Pipeline
```mermaid
graph TD
    Entry["inspectNativeMacho(src/native/NativeMachoInspection.ts)"] --> Lipo["parseLipoCapture(src/native/parsers/lipo.ts)"]
    Lipo --> Select["selectArchitecture(src/native/MachoArchitectureSelection.ts)"]
    Select --> Slice["RunSliceCommands(otool, nm, dyld_info, dwarfdump)"]
    Slice --> DyldParser["parseDyldExports / parseDyldImports(src/native/parsers/dyldInfo.ts)"]
    DyldParser --> Normalize["Reconcile & Normalize Observation"]
    Normalize --> Result["NativeMachoObservation"]
```

**Key Functions/Classes:**
- `inspectNativeMacho` [src/native/NativeMachoInspection.ts:114-116](): Orchestrates multi-tool slice inspection.
- `parseCodeSignature` [src/native/parsers/codesign.ts:116](): Extracts code signature details from `codesign` output.

Sources:
- [src/native/NativeMachoInspection.ts:114-174]()
- [src/native/parsers/codesign.ts:116]()

## Plist Parsing (`inspect_plist`) & Keyed-Archive Decoding

The `inspect_plist` operation decodes property list files (such as `Info.plist`), handling XML and binary formats while preventing JavaScript integer precision loss. Keyed archives (`NSKeyedArchiver`) are handled separately by `decodeKeyedArchiveBytes` [src/artifacts/apple/KeyedArchiveReader.ts:78-81]().

**Data Flow:**
1. `readPlistJson` or direct byte buffers convert the plist file into structured formats [src/native/parsers/plist.ts:131-137]().
2. Binary property lists are checked for scalar metadata and expansions via `estimateBinaryPlistExpansion` [src/artifacts/apple/KeyedArchiveReader.ts:94-96]().
3. `parseXmlPropertyList` or binary plist deserializers decode representations while maintaining strict scalar type fidelity and limitation tracking [src/artifacts/apple/KeyedArchiveReader.ts:111-121]().

Sources:
- [src/native/parsers/plist.ts:131-137]()
- [src/artifacts/apple/KeyedArchiveReader.ts:78-121]()

## Apple Dispatch Metadata (Objective-C/Swift)

The `inspect_native_dispatch_metadata` operation extracts Objective-C and Swift metadata directly from binary headers, sections, and pointer fixups without launching the application.

**Data Flow:**
1. `inspectAppleDispatchMetadata` reads binary streams and invokes decoding logic [src/native/NativeMacOSProvider.ts:31-31]().
2. The decoder parses Mach-O layouts, pointer fixups, and dispatches facets for Objective-C and Swift classes, protocols, and categories [src/native/AppleDispatchMetadata.test.ts:125-132]().
3. Record budgets and limits control memory usage and prevent resource exhaustion on large binaries.

Sources:
- [src/native/NativeMacOSProvider.ts:31-31]()
- [src/native/AppleDispatchMetadata.test.ts:125-132]()

## Interface Builder and Compiled Archives

The `analyzeInterfaceBuilderBundle` function scans local application bundles for compiled Interface Builder artifacts (`.nib` and `.storyboardc`) [src/artifacts/apple/InterfaceBuilderAnalysis.ts:89-94]().

**Data Flow:**
1. Files are read via `DirectoryArtifactReader` [src/artifacts/apple/InterfaceBuilderAnalysis.ts:102-102]().
2. Archives with NIB signatures or binary property lists are preflight-decoded with budget constraints (`InterfaceBuilderDecodeBudget`) [src/artifacts/apple/InterfaceBuilderAnalysis.ts:125-127]().
3. Parsed records are transformed into normalized graph structures via `buildInterfaceBuilderAnalysis` [src/artifacts/apple/InterfaceBuilderAnalysis.ts:48-52]().

Sources:
- [src/artifacts/apple/InterfaceBuilderAnalysis.ts:48-52, 89-127]()

## Dylib Resolution and Mach-O Load Commands

The provider includes low-level loaders like `readMachoContainer` [src/artifacts/apple/MachoLoadCommandReader.ts:144-147]() that decode dependent libraries, `LC_RPATH` search paths, and build versions directly from binary headers without requiring external toolchain processes. Slices are selected via `selectMachoSlice` [src/native/AppleMachoSelection.ts:92-96](), and dependency resolution functions like `traceDylibResolution` [src/artifacts/apple/DylibResolutionReader.ts:33-33]() trace dependency closures across application bundles.

Sources:
- [src/artifacts/apple/MachoLoadCommandReader.ts:144-147]()
- [src/native/AppleMachoSelection.ts:92-96]()
- [src/artifacts/apple/DylibResolutionReader.ts:33-33]()

---

# Page: Managed (.NET) Provider

# Managed (.NET) Provider

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/managed/managed-code-analysis.md](docs/guides/managed/managed-code-analysis.md)
- [src/application/ReconstructionCoverageService.ts](src/application/ReconstructionCoverageService.ts)
- [src/application/ReconstructionObligationLedgerRequest.ts](src/application/ReconstructionObligationLedgerRequest.ts)
- [src/application/managed/ManagedApplicationGraphService.ts](src/application/managed/ManagedApplicationGraphService.ts)
- [src/application/managed/ManagedMemberComparisonService.ts](src/application/managed/ManagedMemberComparisonService.ts)
- [src/application/managed/ManagedNativeVerificationService.platform.test.ts](src/application/managed/ManagedNativeVerificationService.platform.test.ts)
- [src/application/managed/ManagedNativeVerificationService.ts](src/application/managed/ManagedNativeVerificationService.ts)
- [src/application/managed/ManagedReconstructionService.test.ts](src/application/managed/ManagedReconstructionService.test.ts)
- [src/application/managed/ManagedReconstructionService.ts](src/application/managed/ManagedReconstructionService.ts)
- [src/cli/managedCommands.ts](src/cli/managedCommands.ts)
- [src/contracts/managed/managedWorkflowExamples.ts](src/contracts/managed/managedWorkflowExamples.ts)
- [src/contracts/managed/managedWorkflowToolContracts.ts](src/contracts/managed/managedWorkflowToolContracts.ts)
- [src/contracts/workflowInputContracts.test.ts](src/contracts/workflowInputContracts.test.ts)
- [src/domain/managed/managedArtifact.ts](src/domain/managed/managedArtifact.ts)
- [src/domain/managed/managedMemberComparison.ts](src/domain/managed/managedMemberComparison.ts)
- [src/domain/managed/managedMemberComparisonCoverage.ts](src/domain/managed/managedMemberComparisonCoverage.ts)
- [src/domain/managed/managedMemberComparisonItems.ts](src/domain/managed/managedMemberComparisonItems.ts)
- [src/domain/managed/managedMemberComparisonMatch.ts](src/domain/managed/managedMemberComparisonMatch.ts)
- [src/domain/managed/managedNativeVerification.ts](src/domain/managed/managedNativeVerification.ts)
- [src/domain/managed/managedNativeVerificationMatch.ts](src/domain/managed/managedNativeVerificationMatch.ts)
- [src/domain/managed/managedNativeVerificationSchemas.ts](src/domain/managed/managedNativeVerificationSchemas.ts)
- [src/domain/managed/managedNativeVerificationSource.test.ts](src/domain/managed/managedNativeVerificationSource.test.ts)
- [src/domain/managed/managedNativeVerificationSource.ts](src/domain/managed/managedNativeVerificationSource.ts)
- [src/domain/managed/managedReconstruction.ts](src/domain/managed/managedReconstruction.ts)
- [src/dotnet/ManagedArtifactInspector.test.ts](src/dotnet/ManagedArtifactInspector.test.ts)
- [src/dotnet/ManagedArtifactInspector.ts](src/dotnet/ManagedArtifactInspector.ts)
- [src/dotnet/ManagedCilDecoding.test.ts](src/dotnet/ManagedCilDecoding.test.ts)
- [src/dotnet/ManagedCliHeaderRange.test.ts](src/dotnet/ManagedCliHeaderRange.test.ts)
- [src/dotnet/ManagedMemberInspector.test.ts](src/dotnet/ManagedMemberInspector.test.ts)
- [src/dotnet/ManagedMemberInspector.ts](src/dotnet/ManagedMemberInspector.ts)
- [src/dotnet/ManagedMemberInspectorCore.ts](src/dotnet/ManagedMemberInspectorCore.ts)
- [src/dotnet/ManagedMemberInstructionDecoder.ts](src/dotnet/ManagedMemberInstructionDecoder.ts)
- [src/dotnet/ManagedMemberRows.ts](src/dotnet/ManagedMemberRows.ts)
- [src/dotnet/ManagedMetadataHeaps.test.ts](src/dotnet/ManagedMetadataHeaps.test.ts)
- [src/dotnet/ManagedMetadataHeaps.ts](src/dotnet/ManagedMetadataHeaps.ts)
- [src/dotnet/ManagedMetadataInventory.ts](src/dotnet/ManagedMetadataInventory.ts)
- [src/dotnet/ManagedMetadataInventoryRows.ts](src/dotnet/ManagedMetadataInventoryRows.ts)
- [src/dotnet/ManagedMetadataLayout.ts](src/dotnet/ManagedMetadataLayout.ts)
- [src/dotnet/ManagedMethodBodyReader.ts](src/dotnet/ManagedMethodBodyReader.ts)
- [src/dotnet/ManagedMethodDefinitionRows.ts](src/dotnet/ManagedMethodDefinitionRows.ts)
- [src/dotnet/ManagedMethodSpecs.ts](src/dotnet/ManagedMethodSpecs.ts)
- [src/dotnet/ManagedNativeBoundaryHelpers.ts](src/dotnet/ManagedNativeBoundaryHelpers.ts)
- [src/dotnet/ManagedNativeBoundaryInspector.test.ts](src/dotnet/ManagedNativeBoundaryInspector.test.ts)
- [src/dotnet/ManagedNativeBoundaryInspector.ts](src/dotnet/ManagedNativeBoundaryInspector.ts)
- [src/dotnet/ManagedPe.fixture.ts](src/dotnet/ManagedPe.fixture.ts)
- [src/dotnet/ManagedPeInspectionEnvelope.ts](src/dotnet/ManagedPeInspectionEnvelope.ts)
- [src/dotnet/ManagedPeReader.ts](src/dotnet/ManagedPeReader.ts)
- [src/dotnet/ManagedReaderFailure.ts](src/dotnet/ManagedReaderFailure.ts)
- [src/dotnet/ManagedSignatureResolution.test.ts](src/dotnet/ManagedSignatureResolution.test.ts)
- [src/dotnet/ManagedSignatureTypeNames.test.ts](src/dotnet/ManagedSignatureTypeNames.test.ts)
- [src/dotnet/ManagedSignatureTypeNames.ts](src/dotnet/ManagedSignatureTypeNames.ts)
- [src/dotnet/ManagedSnapshot.ts](src/dotnet/ManagedSnapshot.ts)
- [src/dotnet/ManagedStaticProvider.ts](src/dotnet/ManagedStaticProvider.ts)
- [src/dotnet/ManagedTypeNames.ts](src/dotnet/ManagedTypeNames.ts)
- [src/server/registerApplicationTools/traceSemantics.ts](src/server/registerApplicationTools/traceSemantics.ts)
- [src/server/registerInvestigationTools/helpers.ts](src/server/registerInvestigationTools/helpers.ts)
- [src/server/registerManagedWorkflowTools/compareManagedMembers.ts](src/server/registerManagedWorkflowTools/compareManagedMembers.ts)
- [src/server/registerManagedWorkflowTools/importManagedReconstruction.ts](src/server/registerManagedWorkflowTools/importManagedReconstruction.ts)
- [src/server/registerManagedWorkflowTools/projectManagedApplicationGraph.ts](src/server/registerManagedWorkflowTools/projectManagedApplicationGraph.ts)
- [src/server/registerManagedWorkflowTools/verifyManagedNativeBoundaries.ts](src/server/registerManagedWorkflowTools/verifyManagedNativeBoundaries.ts)
- [tests/acceptance/managedCliOutput.test.ts](tests/acceptance/managedCliOutput.test.ts)
- [tests/acceptance/managedWorkflowExamples.test.ts](tests/acceptance/managedWorkflowExamples.test.ts)
- [tests/boundary/cli/inlineEvidenceBundleKind.test.ts](tests/boundary/cli/inlineEvidenceBundleKind.test.ts)
- [tests/boundary/cli/managedMemberComparisonCli.test.ts](tests/boundary/cli/managedMemberComparisonCli.test.ts)
- [tests/boundary/mcp/ghidraProfileRefusalMcp.test.ts](tests/boundary/mcp/ghidraProfileRefusalMcp.test.ts)
- [tests/boundary/mcp/managedEvidenceReferencesMcp.test.ts](tests/boundary/mcp/managedEvidenceReferencesMcp.test.ts)
- [tests/boundary/mcp/managedMcp.test.ts](tests/boundary/mcp/managedMcp.test.ts)
- [tests/boundary/mcp/managedNativeVerificationAdapters.test.ts](tests/boundary/mcp/managedNativeVerificationAdapters.test.ts)
- [tests/boundary/mcp/managedWorkflowUnknownIdentityMcp.test.ts](tests/boundary/mcp/managedWorkflowUnknownIdentityMcp.test.ts)
- [tests/boundary/mcp/workflowUnknownIdentityMcp.test.ts](tests/boundary/mcp/workflowUnknownIdentityMcp.test.ts)
- [tests/boundary/providers/managed/managedHashCancellation.test.ts](tests/boundary/providers/managed/managedHashCancellation.test.ts)
- [tests/boundary/providers/managed/managedMemberComparison.test.ts](tests/boundary/providers/managed/managedMemberComparison.test.ts)
- [tests/boundary/providers/managed/managedMemberComparisonFromMetadata.test.ts](tests/boundary/providers/managed/managedMemberComparisonFromMetadata.test.ts)
- [tests/boundary/providers/managed/managedStaticProvider.test.ts](tests/boundary/providers/managed/managedStaticProvider.test.ts)
- [tests/conformance/providers/managed/managedNativeVerification.test.ts](tests/conformance/providers/managed/managedNativeVerification.test.ts)

</details>



REA provides inspection capabilities for .NET PE/CLI artifacts without loading or executing their target code `[docs/managed-code-analysis.md:3-5]()`. The managed provider identifies assemblies, inspects metadata and Common Intermediate Language (CIL), compares members across builds, and correlates declared native calls with exported native evidence `[docs/managed-code-analysis.md:3-5]()`.

## Purpose and Scope

The managed provider exposes static inspection capabilities through core tools available via both MCP and CLI interfaces `[docs/managed-code-analysis.md:9-22]()`:
- `inspect_managed_artifact` (`src/dotnet/ManagedArtifactInspector.ts`) `[src/dotnet/ManagedArtifactInspector.ts:1-10]()`
- `inspect_managed_members` (`src/dotnet/ManagedMemberInspector.ts`) `[src/dotnet/ManagedMemberInspector.ts:172-188]()`
- `inspect_managed_native_boundaries` (`src/dotnet/ManagedNativeBoundaryInspector.ts`) `[src/dotnet/ManagedNativeBoundaryInspector.ts:1-15]()`
- `compare_managed_members` (`src/application/managed/ManagedMemberComparisonService.ts`) `[src/application/managed/ManagedMemberComparisonService.ts:1-15]()`
- `verify_managed_native_boundaries` (`src/application/managed/ManagedNativeVerificationService.ts`) `[tests/conformance/providers/managed/managedNativeVerification.test.ts:13-15]()`
- `import_managed_reconstruction` (`src/server/registerManagedWorkflowTools/importManagedReconstruction.ts`) `[src/server/registerManagedWorkflowTools/importManagedReconstruction.ts:1-15]()`

These components operate strictly on admitted PE/CLI bytes and metadata heaps `[src/dotnet/ManagedMemberInspector.ts:114-135]()`.

Sources:
- `[docs/managed-code-analysis.md:1-25]()`
- `[src/dotnet/ManagedArtifactInspector.ts:1-10]()`
- `[src/dotnet/ManagedMemberInspector.ts:172-188]()`

## ManagedStaticProvider Architecture

The `ManagedStaticProvider` coordinates static parsing routines by delegating specific analysis tasks to dedicated domain and infrastructure modules `[src/dotnet/ManagedStaticProvider.ts:1-30]()`.

```mermaid
graph TD
    subgraph NaturalLanguageSpaceToCodeEntitySpace["Natural Language Space to Code Entity Space"]
        MSP["ManagedStaticProvider"]
        MAI["ManagedArtifactInspector.ts"]
        MMI["ManagedMemberInspector.ts"]
        MNI["ManagedNativeBoundaryInspector.ts"]
        MCS["ManagedMemberComparisonService.ts"]
        
        PER["ManagedPeReader.ts"]
        MLY["ManagedMetadataLayout.ts"]
        MIN["ManagedMetadataInventory.ts"]
        MHR["ManagedMetadataHeaps.ts"]
        
        MSP -->|"Artifact Identity"| MAI
        MSP -->|"Member Inspection"| MMI
        MSP -->|"Native Boundaries"| MNI
        MSP -->|"Member Comparison"| MCS
        
        MAI --> PER
        MMI --> PER
        MNI --> PER
        
        PER --> MLY
        MLY --> MIN
        MIN --> MHR
    end
```
Title: "ManagedStaticProvider and Core Parsers Architecture"
Sources:
- `[src/dotnet/ManagedArtifactInspector.ts:1-30]()`
- `[src/dotnet/ManagedMemberInspector.ts:103-130]()`
- `[src/dotnet/ManagedNativeBoundaryInspector.ts:94-121]()`
- `[src/dotnet/ManagedPeReader.ts:55-67]()`

## ManagedPeReader and PE Layout

The `ManagedPeReader` module parses Portable Executable container structures to locate CLI metadata headers and data directories `[src/dotnet/ManagedPeReader.ts:1-32]()`.

Key responsibilities include:
- Validating DOS headers, PE signatures, and COFF/Optional headers `[src/dotnet/ManagedPeReader.ts:20-60]()`.
- Mapping Relative Virtual Addresses (RVAs) to file offsets via `rvaToOffset` `[src/dotnet/ManagedPeReader.ts:50-70]()`.
- Extracting the CLI header, runtime version flags, and directory bounds `[src/dotnet/ManagedPeReader.ts:20-40]()`.
- Raising structured `ManagedReaderFailure` exceptions when boundaries are violated `[src/dotnet/ManagedReaderFailure.ts:1-15]()`.

Sources:
- `[src/dotnet/ManagedPeReader.ts:20-67]()`
- `[src/dotnet/ManagedReaderFailure.ts:1-25]()`

## Metadata Heaps and Inventory Rows

Metadata decoding relies on layout and inventory extractors that map raw heap structures into structured records `[src/dotnet/ManagedMetadataLayout.ts:1-25]()`.

```mermaid
graph TD
    subgraph MetadataInventoryFlow["Metadata Inventory Flow"]
        PEReader["ManagedPeReader.ts"] -->|"CLI Directory"| MetadataLayout["ManagedMetadataLayout.ts"]
        MetadataLayout -->|"Stream Offsets"| MetadataInventory["ManagedMetadataInventory.ts"]
        MetadataInventory -->|"Row Cursors"| InventoryRows["ManagedMetadataInventoryRows.ts"]
        InventoryRows -->|"Heap Blobs/Strings"| MetadataHeaps["ManagedMetadataHeaps.ts"]
    end
```
Title: "Metadata Inventory and Heap Resolution Flow"
Sources:
- `[src/dotnet/ManagedMetadataLayout.ts:1-20]()`
- `[src/dotnet/ManagedMetadataInventory.ts:1-25]()`
- `[src/dotnet/ManagedMetadataInventoryRows.ts:1-30]()`
- `[src/dotnet/ManagedMetadataHeaps.ts:1-30]()`

`ManagedMetadataInventoryRows` parses specialized metadata records such as modules (`readModule`), assemblies (`readAssembly`), and assembly references (`readAssemblyReference`) `[src/dotnet/ManagedMetadataInventoryRows.ts:64-192]()`.

Sources:
- `[src/dotnet/ManagedMetadataLayout.ts:1-30]()`
- `[src/dotnet/ManagedMetadataInventory.ts:1-30]()`
- `[src/dotnet/ManagedMetadataInventoryRows.ts:62-209]()`

## Member Inspector and CIL Decoding

The member inspection subsystem extracts types, fields, methods, and method bodies without execution `[src/dotnet/ManagedMemberInspector.ts:172-189]()`.

- **Types and Fields**: `parseTypes` and `parseFields` extract definitions and ranges using `ManagedMemberRows.ts` `[src/dotnet/ManagedMemberRows.ts:63-165]()`.
- **Method Bodies**: `ManagedMethodBodyReader.ts` parses tiny and fat method header formats, local variable signatures, and exception handling clauses `[src/dotnet/ManagedMethodBodyReader.ts:1-30]`.
- **Instruction Decoding**: `ManagedMemberInstructionDecoder.ts` decodes CIL byte streams into instruction anchors, identifying opcodes, operands, call edges, and field accesses `[src/dotnet/ManagedMemberInstructionDecoder.ts:1-100]()`.

Sources:
- `[src/dotnet/ManagedMemberInspector.ts:165-180]()`
- `[src/dotnet/ManagedMemberRows.ts:48-114]()`
- `[src/dotnet/ManagedMethodBodyReader.ts:1-40]()`
- `[src/dotnet/ManagedMemberInstructionDecoder.ts:18-100]()`

## Native Boundary Inspection

`ManagedNativeBoundaryInspector` inspects P/Invoke imports, module references, and native implementation markers `[src/dotnet/ManagedNativeBoundaryInspector.ts:1-30]()`.

- `parseImplMaps` extracts `ImplMap` metadata table rows corresponding to unmanaged target exports `[src/dotnet/ManagedNativeBoundaryHelpers.ts:1-40]()`.
- `nativeImplementations` identifies methods backed by native implementations via implementation flags `[src/dotnet/ManagedNativeBoundaryHelpers.ts:30-45]()`.
- Verification services check these declarations against external export evidence `[tests/conformance/providers/managed/managedNativeVerification.test.ts:155-189]()`.

Sources:
- `[src/dotnet/ManagedNativeBoundaryInspector.ts:124-192]()`
- `[src/dotnet/ManagedNativeBoundaryHelpers.ts:1-58]()`

## Member Comparison Across Builds

`compareManagedMembers` matches members across distinct builds to detect additions, removals, and modifications without relying solely on names `[tests/boundary/providers/managed/managedMemberComparisonFromMetadata.test.ts:28-46]()`.

Comparison strategy tiers:
1. **Exact CIL and Signature**: Strongest match indicating identical execution semantics and type signatures `[src/domain/managed/managedMemberComparisonItems.ts:111-180]()`.
2. **Exact Signature**: Matches methods with modified CIL but identical signatures `[src/domain/managed/managedMemberComparisonItems.ts:111-115]()`.
3. **Structural Shape**: Fallback heuristics matching method shapes when signatures or tokens shift across compiler passes `[src/domain/managed/managedMemberComparisonItems.ts:132-152]()`.

Sources:
- `[tests/boundary/providers/managed/managedMemberComparisonFromMetadata.test.ts:6-121]()`
- `[src/application/managed/ManagedMemberComparisonService.ts:1-25]()`

## Managed Workflow Services

Higher-level application services integrate managed inspection findings into REA workflows:
- `ManagedReconstructionService`: Imports and correlates decompiled code with static member definitions `[src/domain/managed/managedReconstruction.ts:1-20]()`.
- `ManagedNativeVerificationService`: Verifies native boundary declarations against symbol ledgers `[src/application/managed/ManagedNativeVerificationService.ts:1-25]()`.
- `ManagedApplicationGraphService`: Projects managed nodes and call edges into the overarching application analysis graph `[docs/managed-code-analysis.md:19-19]()`.

Sources:
- `[docs/managed-code-analysis.md:16-20]()`
- `[src/application/managed/ManagedMemberComparisonService.ts:1-20]()`
- `[src/domain/managed/managedReconstruction.ts:1-20]()`

---

# Page: Android, Firmware and IDA Providers

# Android, Firmware and IDA Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/android/ReaJadxBridge.java](bridge/android/ReaJadxBridge.java)
- [scripts/lib/native-value-e2e.mjs](scripts/lib/native-value-e2e.mjs)
- [scripts/lib/owned-mcp-stdio.d.mts](scripts/lib/owned-mcp-stdio.d.mts)
- [scripts/verify-apktool.mjs](scripts/verify-apktool.mjs)
- [scripts/verify-real-ida.mjs](scripts/verify-real-ida.mjs)
- [scripts/verify/android/analysis.mjs](scripts/verify/android/analysis.mjs)
- [scripts/verify/android/failure-recovery.mjs](scripts/verify/android/failure-recovery.mjs)
- [scripts/verify/android/metadata.mjs](scripts/verify/android/metadata.mjs)
- [src/adb/AdbCommand.capture.test.ts](src/adb/AdbCommand.capture.test.ts)
- [src/adb/AdbCommand.test.ts](src/adb/AdbCommand.test.ts)
- [src/adb/AdbCommand.ts](src/adb/AdbCommand.ts)
- [src/adb/AdbConfiguration.test.ts](src/adb/AdbConfiguration.test.ts)
- [src/adb/AdbConfiguration.ts](src/adb/AdbConfiguration.ts)
- [src/adb/AdbDeviceOperations.ts](src/adb/AdbDeviceOperations.ts)
- [src/adb/AdbDeviceOutput.test.ts](src/adb/AdbDeviceOutput.test.ts)
- [src/adb/AdbDeviceOutput.ts](src/adb/AdbDeviceOutput.ts)
- [src/adb/AdbProvider.test.ts](src/adb/AdbProvider.test.ts)
- [src/adb/AdbProvider.ts](src/adb/AdbProvider.ts)
- [src/adb/AdbShellOutput.test.ts](src/adb/AdbShellOutput.test.ts)
- [src/adb/AdbShellOutput.ts](src/adb/AdbShellOutput.ts)
- [src/adb/AdbVersionProbe.test.ts](src/adb/AdbVersionProbe.test.ts)
- [src/android/JadxAnalysis.ts](src/android/JadxAnalysis.ts)
- [src/android/JadxConfiguration.ts](src/android/JadxConfiguration.ts)
- [src/android/JadxDoctor.ts](src/android/JadxDoctor.ts)
- [src/android/JadxJavaProbe.ts](src/android/JadxJavaProbe.ts)
- [src/android/JadxOperationTimeout.test.ts](src/android/JadxOperationTimeout.test.ts)
- [src/android/JadxProtocol.ts](src/android/JadxProtocol.ts)
- [src/android/JadxProvider.ts](src/android/JadxProvider.ts)
- [src/android/JadxRelease.ts](src/android/JadxRelease.ts)
- [src/android/JadxSession.ts](src/android/JadxSession.ts)
- [src/apktool/ApktoolCommandCleanup.ts](src/apktool/ApktoolCommandCleanup.ts)
- [src/apktool/ApktoolCommandOutput.ts](src/apktool/ApktoolCommandOutput.ts)
- [src/apktool/ApktoolCommandRecovery.test.ts](src/apktool/ApktoolCommandRecovery.test.ts)
- [src/apktool/ApktoolConfiguration.test.ts](src/apktool/ApktoolConfiguration.test.ts)
- [src/apktool/ApktoolConfiguration.ts](src/apktool/ApktoolConfiguration.ts)
- [src/apktool/ApktoolDecodeOutput.test.ts](src/apktool/ApktoolDecodeOutput.test.ts)
- [src/apktool/ApktoolDecodeOutput.ts](src/apktool/ApktoolDecodeOutput.ts)
- [src/apktool/ApktoolDecodedInventory.ts](src/apktool/ApktoolDecodedInventory.ts)
- [src/apktool/ApktoolProvider.test.ts](src/apktool/ApktoolProvider.test.ts)
- [src/apktool/ApktoolProvider.ts](src/apktool/ApktoolProvider.ts)
- [src/apktool/ApktoolStringTables.test.ts](src/apktool/ApktoolStringTables.test.ts)
- [src/apktool/ApktoolStringTables.ts](src/apktool/ApktoolStringTables.ts)
- [src/apktool/ApktoolVersionProbe.test.ts](src/apktool/ApktoolVersionProbe.test.ts)
- [src/apktool/ApktoolWorkspace.lifecycle.test.ts](src/apktool/ApktoolWorkspace.lifecycle.test.ts)
- [src/apktool/ApktoolWorkspace.ts](src/apktool/ApktoolWorkspace.ts)
- [src/application/adb/AdbDeviceAnalysisService.test.ts](src/application/adb/AdbDeviceAnalysisService.test.ts)
- [src/application/adb/AdbDeviceAnalysisService.ts](src/application/adb/AdbDeviceAnalysisService.ts)
- [src/application/apktool/ApktoolResourceAnalysisService.test.ts](src/application/apktool/ApktoolResourceAnalysisService.test.ts)
- [src/cli/firmwareCommands.ts](src/cli/firmwareCommands.ts)
- [src/contracts/adb/adbToolContracts.ts](src/contracts/adb/adbToolContracts.ts)
- [src/contracts/android/androidToolContracts.ts](src/contracts/android/androidToolContracts.ts)
- [src/contracts/apktool/apktoolToolContracts.ts](src/contracts/apktool/apktoolToolContracts.ts)
- [src/contracts/firmware/firmwareToolContracts.ts](src/contracts/firmware/firmwareToolContracts.ts)
- [src/contracts/firmware/firmwareToolRequirements.ts](src/contracts/firmware/firmwareToolRequirements.ts)
- [src/domain/adb/adbDeviceAnalysis.test.ts](src/domain/adb/adbDeviceAnalysis.test.ts)
- [src/domain/adb/adbDeviceAnalysis.ts](src/domain/adb/adbDeviceAnalysis.ts)
- [src/domain/adb/adbTransportIdentity.ts](src/domain/adb/adbTransportIdentity.ts)
- [src/domain/android/androidAnalysis.ts](src/domain/android/androidAnalysis.ts)
- [src/domain/apktool/apktoolResourceAnalysis.test.ts](src/domain/apktool/apktoolResourceAnalysis.test.ts)
- [src/domain/apktool/apktoolResourceAnalysis.ts](src/domain/apktool/apktoolResourceAnalysis.ts)
- [src/domain/firmware/firmwareAnalysis.ts](src/domain/firmware/firmwareAnalysis.ts)
- [src/firmware/FirmwareCommand.test.ts](src/firmware/FirmwareCommand.test.ts)
- [src/firmware/FirmwareCommand.ts](src/firmware/FirmwareCommand.ts)
- [src/firmware/FirmwareDeadline.test.ts](src/firmware/FirmwareDeadline.test.ts)
- [src/firmware/FirmwareDeadline.ts](src/firmware/FirmwareDeadline.ts)
- [src/firmware/FirmwareFailures.ts](src/firmware/FirmwareFailures.ts)
- [src/firmware/FirmwareFiles.ts](src/firmware/FirmwareFiles.ts)
- [src/firmware/FirmwareNestedCoverage.test.ts](src/firmware/FirmwareNestedCoverage.test.ts)
- [src/firmware/FirmwareProvider.ts](src/firmware/FirmwareProvider.ts)
- [src/firmware/FirmwarePublication.ts](src/firmware/FirmwarePublication.ts)
- [src/firmware/FirmwareRelease.ts](src/firmware/FirmwareRelease.ts)
- [src/firmware/FirmwareReports.test.ts](src/firmware/FirmwareReports.test.ts)
- [src/firmware/FirmwareReports.ts](src/firmware/FirmwareReports.ts)
- [src/firmware/FirmwareVersion.ts](src/firmware/FirmwareVersion.ts)
- [src/ida/IdaBusyHealth.test.ts](src/ida/IdaBusyHealth.test.ts)
- [src/ida/IdaBusyHealth.ts](src/ida/IdaBusyHealth.ts)
- [src/ida/IdaCalleeRelationships.test.ts](src/ida/IdaCalleeRelationships.test.ts)
- [src/ida/IdaConfiguration.test.ts](src/ida/IdaConfiguration.test.ts)
- [src/ida/IdaConfiguration.ts](src/ida/IdaConfiguration.ts)
- [src/ida/IdaContainment.test.ts](src/ida/IdaContainment.test.ts)
- [src/ida/IdaMcpConnection.test.ts](src/ida/IdaMcpConnection.test.ts)
- [src/ida/IdaMcpConnection.ts](src/ida/IdaMcpConnection.ts)
- [src/ida/IdaNativeProtocol.test.ts](src/ida/IdaNativeProtocol.test.ts)
- [src/ida/IdaNativeProtocol.ts](src/ida/IdaNativeProtocol.ts)
- [src/ida/IdaOperationFailures.test.ts](src/ida/IdaOperationFailures.test.ts)
- [src/ida/IdaOperationRunner.test.ts](src/ida/IdaOperationRunner.test.ts)
- [src/ida/IdaOperationRunner.ts](src/ida/IdaOperationRunner.ts)
- [src/ida/IdaProtocolValues.ts](src/ida/IdaProtocolValues.ts)
- [src/ida/IdaProviderCapabilities.test.ts](src/ida/IdaProviderCapabilities.test.ts)
- [src/ida/IdaProviderCapabilities.ts](src/ida/IdaProviderCapabilities.ts)
- [src/ida/IdaSessionClient.test.ts](src/ida/IdaSessionClient.test.ts)
- [src/ida/IdaSessionClient.ts](src/ida/IdaSessionClient.ts)
- [tests/boundary/android/JadxAnalysis.test.ts](tests/boundary/android/JadxAnalysis.test.ts)
- [tests/boundary/android/jadxArchiveLifecycle.test.ts](tests/boundary/android/jadxArchiveLifecycle.test.ts)
- [tests/boundary/android/jadxConfiguration.test.ts](tests/boundary/android/jadxConfiguration.test.ts)
- [tests/boundary/android/jadxDoctor.test.ts](tests/boundary/android/jadxDoctor.test.ts)
- [tests/boundary/android/jadxProtocol.test.ts](tests/boundary/android/jadxProtocol.test.ts)
- [tests/boundary/cli/adbCli.test.ts](tests/boundary/cli/adbCli.test.ts)
- [tests/boundary/cli/apktoolLocaleOption.test.ts](tests/boundary/cli/apktoolLocaleOption.test.ts)
- [tests/boundary/cli/idaRetainedCleanupCli.test.ts](tests/boundary/cli/idaRetainedCleanupCli.test.ts)
- [tests/boundary/firmware/firmwareIntegration.test.ts](tests/boundary/firmware/firmwareIntegration.test.ts)
- [tests/boundary/firmware/firmwarePublicationPaths.test.ts](tests/boundary/firmware/firmwarePublicationPaths.test.ts)
- [tests/boundary/firmware/firmwareReportFiles.test.ts](tests/boundary/firmware/firmwareReportFiles.test.ts)
- [tests/boundary/mcp/adbMcp.test.ts](tests/boundary/mcp/adbMcp.test.ts)
- [tests/boundary/mcp/adbStartMcp.test.ts](tests/boundary/mcp/adbStartMcp.test.ts)
- [tests/boundary/mcp/apktoolMcp.test.ts](tests/boundary/mcp/apktoolMcp.test.ts)
- [tests/boundary/mcp/idaTransport.test.ts](tests/boundary/mcp/idaTransport.test.ts)
- [tests/boundary/mcp/nativeDispatchBoundTarget.test.ts](tests/boundary/mcp/nativeDispatchBoundTarget.test.ts)
- [tests/boundary/process/artifactVerifierCleanupOwner.test.ts](tests/boundary/process/artifactVerifierCleanupOwner.test.ts)
- [tests/boundary/process/jadxIntegration.test.ts](tests/boundary/process/jadxIntegration.test.ts)
- [tests/boundary/process/jadxJavaLifecycle.test.ts](tests/boundary/process/jadxJavaLifecycle.test.ts)
- [tests/boundary/process/nativeVerifierCleanup.test.ts](tests/boundary/process/nativeVerifierCleanup.test.ts)
- [tests/boundary/providers/adb/adbCommandFinalization.test.ts](tests/boundary/providers/adb/adbCommandFinalization.test.ts)
- [tests/boundary/providers/hopper/hopperProcedureSelection.test.ts](tests/boundary/providers/hopper/hopperProcedureSelection.test.ts)
- [tests/boundary/providers/ida/calleeRelationships.test.ts](tests/boundary/providers/ida/calleeRelationships.test.ts)
- [tests/boundary/providers/ida/functionIdentity.test.ts](tests/boundary/providers/ida/functionIdentity.test.ts)
- [tests/boundary/providers/ida/verifierObservations.test.ts](tests/boundary/providers/ida/verifierObservations.test.ts)
- [tests/boundary/providers/native/nativeDispatchMetadataFileCleanup.test.ts](tests/boundary/providers/native/nativeDispatchMetadataFileCleanup.test.ts)
- [tests/conformance/android/ReaJadxMetadataRegression.java](tests/conformance/android/ReaJadxMetadataRegression.java)
- [tests/conformance/ida/providerContracts.test.ts](tests/conformance/ida/providerContracts.test.ts)
- [tests/fixtures/android/jadx-mcp.mjs](tests/fixtures/android/jadx-mcp.mjs)
- [tests/fixtures/android/jadx.ts](tests/fixtures/android/jadx.ts)
- [tests/fixtures/firmware/producer.mjs](tests/fixtures/firmware/producer.mjs)
- [tests/fixtures/firmware/provider.ts](tests/fixtures/firmware/provider.ts)
- [tests/fixtures/hopperProcedureSelectionProbe.py](tests/fixtures/hopperProcedureSelectionProbe.py)
- [tests/fixtures/idaMcp.ts](tests/fixtures/idaMcp.ts)
- [tests/fixtures/idaVerifierCleanup.mjs](tests/fixtures/idaVerifierCleanup.mjs)
- [tests/fixtures/idaVerifierCleanupMock.mjs](tests/fixtures/idaVerifierCleanupMock.mjs)
- [tests/fixtures/nativeValueVerifierCleanup.mjs](tests/fixtures/nativeValueVerifierCleanup.mjs)
- [tests/fixtures/nativeVerifierCleanupMock.mjs](tests/fixtures/nativeVerifierCleanupMock.mjs)
- [tests/process-global/apktoolEnvironment.test.ts](tests/process-global/apktoolEnvironment.test.ts)
- [tests/process-global/firmwareFileLifetime.test.ts](tests/process-global/firmwareFileLifetime.test.ts)
- [tests/process-global/firmwarePublicationDeadline.test.ts](tests/process-global/firmwarePublicationDeadline.test.ts)
- [tests/process-global/nativeModuleResolverEnvironment.test.ts](tests/process-global/nativeModuleResolverEnvironment.test.ts)

</details>



This page details the implementation of providers for Android application analysis (covering JADX static analysis, Apktool resource decoding, and ADB device inspection), firmware region inspection and extraction via `binwalk` and `unblob`, and the IDA Pro provider capability surface.

---

## 1. Android Analysis Ecosystem

The Android analysis ecosystem in REA encompasses static analysis of APKs and JAR files via JADX, resource decoding via Apktool, and device inspection/acquisition via the Android Debug Bridge (ADB).

### JADX Static Analysis Provider

The `JadxProvider` acts as the interface between REA's application layer and the JADX headless MCP tool. It manages the lifecycle of JADX processes and IPC communication.

1.  **Initialization**: When an Android analysis operation is requested, `AndroidAnalysisService` creates or invokes a `JadxProvider` instance [tests/boundary/process/jadxIntegration.test.ts:71-79]().
2.  **Session Management**: The `JadxProvider` maintains `JadxSession` instances. Each session corresponds to a specific APK/JAR and JADX engine configuration. Sessions are retired if APK bytes, JADX engine bytes, or JVM options change [tests/boundary/process/jadxIntegration.test.ts:60-126]().
3.  **Process Launch & Transport**: The session launches JADX via MCP transport using an owned subprocess with NDJSON over a Unix socket or named pipe [tests/boundary/process/jadxIntegration.test.ts:27-31]().
4.  **Execution & Result Mapping**: Analysis requests (e.g., `inspect_android_package`, `inspect_android_class`) are processed and mapped to RET/REA's canonical schemas [tests/boundary/process/jadxIntegration.test.ts:87-90]().

Title: Android JADX Analysis Data Flow
```mermaid
graph TD
    AndroidAnalysisService["AndroidAnalysisService"] -->|Spawns| JadxProvider["JadxProvider"]
    JadxProvider -->|Manages| JadxSession["JadxSession"]
    JadxSession -->|Transport| JadxMcpTransport["JadxMcpTransport"]
    JadxMcpTransport -->|NDJSON IPC| JadxProcess["JadxProcess"]
```
Sources:
- [src/android/JadxProvider.ts]()
- [tests/boundary/process/jadxIntegration.test.ts:71-122]()

### Apktool Resource Decoding

The `ApktoolProvider` handles APK resource decoding, manifest extraction, and string analysis [src/apktool/ApktoolProvider.ts:74-78](). It coordinates bounded command execution via `runOwnedCommand` [src/apktool/ApktoolProvider.ts:135-154]() and parses output via `parseApktoolYml` and `parseManifestPackage` [src/apktool/ApktoolProvider.ts:71-74]().

Sources:
- [src/apktool/ApktoolProvider.ts:74-78]()
- [src/apktool/ApktoolProvider.ts:135-154]()
- [src/apktool/ApktoolProvider.ts:71-74]()

### ADB Device Analysis (`AdbProvider`)

The `AdbProvider` inspects connected devices, reads device states, and transfers files and packages through the host's `adb` binary [src/adb/AdbProvider.ts:140-154](). It parses device lists, tracks client state, and executes shell operations with strict timeouts and buffer limits defined in `adbInputSchemas` [src/domain/adb/adbDeviceAnalysis.ts:135-146](). Output parsing handles process listings [src/adb/AdbShellOutput.ts:41-76]() and display densities [src/adb/AdbShellOutput.ts:202-210]().

Sources:
- [src/adb/AdbProvider.ts:140-154]()
- [src/domain/adb/adbDeviceAnalysis.ts:135-146]()
- [src/adb/AdbShellOutput.ts:41-76]()
- [src/adb/AdbShellOutput.ts:202-210]()

---

## 2. Firmware Inspection Provider

The firmware provider integrates `binwalk` and `unblob` for inspecting and extracting regions from firmware binary images.

### Architecture and Data Flow

1.  **Initialization**: `FirmwareAnalysisService` receives a firmware provider instance configured to invoke external tools [tests/boundary/firmware/firmwareIntegration.test.ts:10-12]().
2.  **Tool Invocation**: The provider executes `binwalk` for signature identification and `unblob` for archive/filesystem extraction as bounded child processes [tests/boundary/firmware/firmwareIntegration.test.ts:96-128]().
3.  **Result Normalization**: Output streams are parsed into `FirmwareAnalysisResult` structures, preserving provenance and block offsets [tests/boundary/firmware/firmwareIntegration.test.ts:100-112]().

Title: Firmware Inspection Data Flow
```mermaid
graph TD
    FirmwareAnalysisService["FirmwareAnalysisService"] -->|Invokes| FirmwareProvider["FirmwareProvider"]
    FirmwareProvider -->|Runs Bounded| BinwalkTool["BinwalkTool"]
    FirmwareProvider -->|Runs Bounded| UnblobTool["UnblobTool"]
    BinwalkTool -->|Raw Report| FirmwareProvider
    UnblobTool -->|Extracted Files| FirmwareProvider
```
Sources:
- [src/firmware/FirmwareProvider.ts]()
- [tests/boundary/firmware/firmwareIntegration.test.ts:10-128]()

---

## 3. IDA Pro Provider

The IDA Pro provider (`IdaSessionClient` [src/ida/IdaSessionClient.ts:83-95](), `IdaMcpConnection` [src/ida/IdaMcpConnection.ts](), and `IdaOperationRunner` [src/ida/IdaOperationRunner.ts:102-127]()) adapts external IDA Pro MCP servers (such as `mrexodia/ida-pro-mcp` or native plugins) into REA's native analysis tool contracts.

### Protocol Modes and Lifecycle

The IDA provider supports three operational profiles checked against capabilities before analysis execution:
1.  **Attached (Legacy GUI Tools)**: Connects to an already-open IDA GUI instance using legacy tools (`get_metadata`, `list_functions`, `decompile_function`) [src/ida/IdaSessionClient.ts:71-82]().
2.  **Headless (Database Supervisor)**: Uses database supervisor APIs (`idb_open`, `idb_list`, `idb_close`) for batch or headless inspection [src/ida/IdaSessionClient.ts:84-95]().
3.  **Native Plugin Protocol**: Interfaces via Streamable HTTP/WebSocket endpoints supporting custom resource reads.

### Key Components

*   **`IdaSessionClient`**: Manages the session lifecycle, serializing operation queues and verifying database identity and image base around requests [src/ida/IdaSessionClient.ts:102-138]().
*   **`IdaMcpConnection`**: Abstracts the MCP transport layer (Stdio or Streamable HTTP), decoding tool results and redacting diagnostic output [src/ida/IdaSessionClient.test.ts:118-137]().
*   **`IdaOperationRunner`**: Translates higher-level analysis queries (such as pagination, procedure resolution, string searches, and decompilation) into upstream protocol calls [src/ida/IdaOperationRunner.ts:129-171]().

Title: IDA Pro Provider Architecture
```mermaid
graph TD
    IdaSessionClient["IdaSessionClient"] -->|Invokes| IdaOperationRunner["IdaOperationRunner"]
    IdaOperationRunner -->|Sends Call| IdaMcpConnection["IdaMcpConnection"]
    IdaMcpConnection -->|MCP Transport Stdio / HTTP| UpstreamIdaMcpServer["UpstreamIdaMcpServer"]
    UpstreamIdaMcpServer -->|JSON-RPC / NDJSON| IdaMcpConnection
    IdaMcpConnection -->|Decodes Tool Result| IdaOperationRunner
    IdaOperationRunner -->|Returns Dossier / Inventory| IdaSessionClient
```
Sources:
- [src/ida/IdaSessionClient.ts:71-138]()
- [src/ida/IdaOperationRunner.ts:102-171]()
- [src/ida/IdaSessionClient.test.ts:118-137]()

---

# Page: Debuggers and Dynamic Instrumentation

# Debuggers and Dynamic Instrumentation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/native/rea_lldb_tracer.py](bridge/native/rea_lldb_tracer.py)
- [bridge/native/test_rea_lldb_tracer.py](bridge/native/test_rea_lldb_tracer.py)
- [docs/design/limits-and-recovery.md](docs/design/limits-and-recovery.md)
- [docs/guides/runtime/frida-instrumentation.md](docs/guides/runtime/frida-instrumentation.md)
- [docs/reverse-engineering-tools.md](docs/reverse-engineering-tools.md)
- [scripts/verify-real-cutter.mjs](scripts/verify-real-cutter.mjs)
- [src/application/AnalysisSettings.test.ts](src/application/AnalysisSettings.test.ts)
- [src/application/AnalysisSettings.ts](src/application/AnalysisSettings.ts)
- [src/application/frida/FridaInstrumentationPort.ts](src/application/frida/FridaInstrumentationPort.ts)
- [src/application/frida/FridaInstrumentationService.test.ts](src/application/frida/FridaInstrumentationService.test.ts)
- [src/application/frida/FridaInstrumentationService.ts](src/application/frida/FridaInstrumentationService.ts)
- [src/cli/cutterCommands.ts](src/cli/cutterCommands.ts)
- [src/cli/fridaCommands.ts](src/cli/fridaCommands.ts)
- [src/cli/webModuleCommands.ts](src/cli/webModuleCommands.ts)
- [src/cli/webSourceLocationCommands.ts](src/cli/webSourceLocationCommands.ts)
- [src/config/debuggerSessionLimits.test.ts](src/config/debuggerSessionLimits.test.ts)
- [src/config/debuggerSessionLimits.ts](src/config/debuggerSessionLimits.ts)
- [src/config/runtimeAnalysisSettings.ts](src/config/runtimeAnalysisSettings.ts)
- [src/config/windowsChangeTimeSettle.test.ts](src/config/windowsChangeTimeSettle.test.ts)
- [src/config/windowsChangeTimeSettle.ts](src/config/windowsChangeTimeSettle.ts)
- [src/contracts/analysisSettingsContracts.ts](src/contracts/analysisSettingsContracts.ts)
- [src/contracts/cutterToolContracts.ts](src/contracts/cutterToolContracts.ts)
- [src/contracts/fridaToolContracts.test.ts](src/contracts/fridaToolContracts.test.ts)
- [src/contracts/fridaToolContracts.ts](src/contracts/fridaToolContracts.ts)
- [src/contracts/gdbToolContracts.ts](src/contracts/gdbToolContracts.ts)
- [src/contracts/rizinDebugToolContracts.ts](src/contracts/rizinDebugToolContracts.ts)
- [src/cutter/CutterBridgeClient.ts](src/cutter/CutterBridgeClient.ts)
- [src/cutter/CutterBridgeService.ts](src/cutter/CutterBridgeService.ts)
- [src/cutter/cutterAuthenticatedResponse.test.ts](src/cutter/cutterAuthenticatedResponse.test.ts)
- [src/cutter/cutterAuthenticatedResponse.ts](src/cutter/cutterAuthenticatedResponse.ts)
- [src/domain/analysisSettingDefinitions.ts](src/domain/analysisSettingDefinitions.ts)
- [src/domain/analysisSettings.ts](src/domain/analysisSettings.ts)
- [src/domain/configurationErrors.ts](src/domain/configurationErrors.ts)
- [src/domain/cutterDiscovery.ts](src/domain/cutterDiscovery.ts)
- [src/domain/fridaCapturePolicy.ts](src/domain/fridaCapturePolicy.ts)
- [src/domain/fridaRemoteAddress.ts](src/domain/fridaRemoteAddress.ts)
- [src/domain/native/nativeCallObservation.ts](src/domain/native/nativeCallObservation.ts)
- [src/domain/native/nativeCallPartialObservation.ts](src/domain/native/nativeCallPartialObservation.ts)
- [src/domain/portableSchemaPatterns.test.ts](src/domain/portableSchemaPatterns.test.ts)
- [src/frida/FridaInstrumentationManager.test.ts](src/frida/FridaInstrumentationManager.test.ts)
- [src/frida/FridaInstrumentationManager.ts](src/frida/FridaInstrumentationManager.ts)
- [src/frida/fridaCaptureLimits.ts](src/frida/fridaCaptureLimits.ts)
- [src/gdb/GdbSessionManager.ts](src/gdb/GdbSessionManager.ts)
- [src/kuna/KunaConfiguration.ts](src/kuna/KunaConfiguration.ts)
- [src/native/LldbCallTracer.ts](src/native/LldbCallTracer.ts)
- [src/native/LldbRetainedObservations.ts](src/native/LldbRetainedObservations.ts)
- [src/native/NativeCallObservation.ts](src/native/NativeCallObservation.ts)
- [src/process/ownedDebuggerSession.ts](src/process/ownedDebuggerSession.ts)
- [src/rizin/RizinDebugSessionManager.ts](src/rizin/RizinDebugSessionManager.ts)
- [src/server/registerFridaTools.ts](src/server/registerFridaTools.ts)
- [stryker.semantics.config.mjs](stryker.semantics.config.mjs)
- [tests/acceptance/analysisSettingsMcp.test.ts](tests/acceptance/analysisSettingsMcp.test.ts)
- [tests/acceptance/setup/hermesAnchoredEntrySetup.test.ts](tests/acceptance/setup/hermesAnchoredEntrySetup.test.ts)
- [tests/boundary/cli/cutterCommands.test.ts](tests/boundary/cli/cutterCommands.test.ts)
- [tests/boundary/cli/fridaCli.test.ts](tests/boundary/cli/fridaCli.test.ts)
- [tests/boundary/filesystem/targetDiagnostics.test.ts](tests/boundary/filesystem/targetDiagnostics.test.ts)
- [tests/boundary/mcp/advertisedPatternsVMode.test.ts](tests/boundary/mcp/advertisedPatternsVMode.test.ts)
- [tests/boundary/mcp/cutterCancellationMcp.test.ts](tests/boundary/mcp/cutterCancellationMcp.test.ts)
- [tests/boundary/mcp/fridaLifecycleMcp.test.ts](tests/boundary/mcp/fridaLifecycleMcp.test.ts)
- [tests/boundary/mcp/fridaMcp.test.ts](tests/boundary/mcp/fridaMcp.test.ts)
- [tests/boundary/mcp/nativeCallObservationMcp.test.ts](tests/boundary/mcp/nativeCallObservationMcp.test.ts)
- [tests/boundary/mcp/rizinPendingOutput.test.ts](tests/boundary/mcp/rizinPendingOutput.test.ts)
- [tests/boundary/process/ownedDebuggerSession.test.ts](tests/boundary/process/ownedDebuggerSession.test.ts)
- [tests/boundary/providers/CutterBridgeCapacity.test.ts](tests/boundary/providers/CutterBridgeCapacity.test.ts)
- [tests/boundary/providers/CutterBridgeClient.test.ts](tests/boundary/providers/CutterBridgeClient.test.ts)
- [tests/boundary/providers/CutterBridgeService.test.ts](tests/boundary/providers/CutterBridgeService.test.ts)
- [tests/boundary/providers/CutterCommandCancellation.test.ts](tests/boundary/providers/CutterCommandCancellation.test.ts)
- [tests/boundary/providers/GdbSessionManagerCoverage.test.ts](tests/boundary/providers/GdbSessionManagerCoverage.test.ts)
- [tests/boundary/providers/GdbSessionManagers.test.ts](tests/boundary/providers/GdbSessionManagers.test.ts)
- [tests/boundary/providers/RizinDebugSessionAdmission.test.ts](tests/boundary/providers/RizinDebugSessionAdmission.test.ts)
- [tests/boundary/providers/RizinDebugSessionInferiorStdin.test.ts](tests/boundary/providers/RizinDebugSessionInferiorStdin.test.ts)
- [tests/boundary/providers/RizinDebugSessionManagers.test.ts](tests/boundary/providers/RizinDebugSessionManagers.test.ts)
- [tests/boundary/providers/RizinTestInferiorTty.ts](tests/boundary/providers/RizinTestInferiorTty.ts)
- [tests/boundary/providers/cutterBridgeProducer.test.ts](tests/boundary/providers/cutterBridgeProducer.test.ts)
- [tests/boundary/providers/cutterBridgeRequestLimit.test.ts](tests/boundary/providers/cutterBridgeRequestLimit.test.ts)
- [tests/boundary/providers/cutterUtf8Socket.test.ts](tests/boundary/providers/cutterUtf8Socket.test.ts)
- [tests/boundary/providers/native/lldbCallTracerFailures.test.ts](tests/boundary/providers/native/lldbCallTracerFailures.test.ts)
- [tests/boundary/providers/native/lldbPrelaunchCleanup.test.ts](tests/boundary/providers/native/lldbPrelaunchCleanup.test.ts)
- [tests/boundary/providers/native/lldbRetainedObservations.test.ts](tests/boundary/providers/native/lldbRetainedObservations.test.ts)
- [tests/boundary/providers/native/nativeCallObservation.test.ts](tests/boundary/providers/native/nativeCallObservation.test.ts)
- [tests/process-global/commandFinalizationCancellation.test.ts](tests/process-global/commandFinalizationCancellation.test.ts)
- [vitest.reverse-tools-semantics.config.ts](vitest.reverse-tools-semantics.config.ts)

</details>



Purpose and scope: This leaf page documents REA's dynamic instrumentation and debugger integration subsystems, covering the LLDB call tracing bridge (`LldbCallTracer`), Frida instrumentation manager (`FridaInstrumentationManager`), GDB/Rizin debug session contracts (`GdbSessionManager`), Pwndbg/Pwntools recorded-crash providers (`PwntoolsDecoder`), the Cutter bridge, and their associated process ownership rules and tool contracts.

---

## 1. LLDB Call Tracing Architecture and Bridge

The LLDB call tracing subsystem launches a native target process as an owned subprocess under LLDB (`lldb --batch`), executes the embedded Python bridge script `bridge/native/rea_lldb_tracer.py`, and records bounded executions into function or Objective-C method breakpoints without executing user-supplied expressions.

The orchestration is implemented by `LldbCallTracer` in `src/native/LldbCallTracer.ts` [src/native/LldbCallTracer.ts:1-50](), which interacts with the Python helper `bridge/native/rea_lldb_tracer.py` [bridge/native/rea_lldb_tracer.py:1-10](). Input constraints are validated via `nativeCallObservationInputSchema` in `src/domain/native/nativeCallObservation.ts` [src/domain/native/nativeCallObservation.ts:75-116](), exposed under the MCP and CLI tool contract `observe_native_calls`. 

```mermaid
graph TD
    UserRequest["Natural Language Request: Trace Native Calls"] --> ToolSelection["observe_native_calls Tool Contract"]
    ToolSelection --> Tracer["LldbCallTracer.trace() in src/native/LldbCallTracer.ts"]
    Tracer --> Runtime["PrivateRuntimeRoot.create()"]
    Tracer --> Runner["spawnOwnedProviderProcess()"]
    Runner --> Script["bridge/native/rea_lldb_tracer.py"]
    Script --> Target["Target Mach-O Process"]
    Target --> BridgeOutput["CapturedOutput & NativeCallEvent"]
    BridgeOutput --> Tracer

    subCode1["src/native/LldbCallTracer.ts:1-50"]:::reference
    subCode2["bridge/native/rea_lldb_tracer.py:1-10"]:::reference
    subCode3["src/domain/native/nativeCallObservation.ts:75-116"]:::reference
```
*Diagram 1: Natural Language to Code Entity mapping for LLDB Call Tracing Bridge Flow.*

Sources: 
- `src/native/LldbCallTracer.ts` [src/native/LldbCallTracer.ts:1-182]()
- `bridge/native/rea_lldb_tracer.py` [bridge/native/rea_lldb_tracer.py:1-10]()
- `src/domain/native/nativeCallObservation.ts` [src/domain/native/nativeCallObservation.ts:75-116]()

---

## 2. Frida Instrumentation Manager and Tool Contracts

Dynamic instrumentation workflows that inject scripts or track runtime hooks utilize Frida contract definitions (`src/contracts/fridaToolContracts.ts`) [tests/boundary/mcp/fridaLifecycleMcp.test.ts:1-50](). These contracts govern hooking JavaScript agents, intercepting native functions, and streaming dynamic message payloads back to REA sessions via `FridaInstrumentationManager` in `src/frida/FridaInstrumentationManager.ts` [src/frida/FridaInstrumentationManager.ts:120-155]().

The Frida instrumentation manager maintains active script lifecycles, message queues, and device connection handles without owning target process lifetimes directly.

```mermaid
graph TD
    McpRequest["Frida MCP Tool Request"] --> Contracts["fridaToolContracts.ts"]
    Contracts --> Manager["FridaInstrumentationManager in src/frida/FridaInstrumentationManager.ts"]
    Manager --> DeviceMgr["DeviceManager (frida library)"]
    DeviceMgr --> TargetApp["Target Application Session"]
    TargetApp --> InjectedScript["ManagedScript & ScriptMessageCapture"]
    InjectedScript --> Stream["MessageFifo Stream"]
    Stream --> Manager

    subCode1["src/frida/FridaInstrumentationManager.ts:120-155"]:::reference
    subCode2["src/contracts/fridaToolContracts.ts:1-30"]:::reference
```
*Diagram 2: Frida Instrumentation Architecture mapping tool requests to Frida managers.*

Sources:
- `src/contracts/fridaToolContracts.ts` [src/contracts/fridaToolContracts.ts:1-35]()
- `src/frida/FridaInstrumentationManager.ts` [src/frida/FridaInstrumentationManager.ts:120-155]()

---

## 3. GDB, Rizin, and Cutter Debug Sessions

REA supports fallback and specialized debug session adapters for non-macOS environments (such as Linux ELF binaries or custom firmware images) via GDB (`GdbSessionManager.ts`) [src/gdb/GdbSessionManager.ts:1-50]() and Rizin protocol handlers (`RizinDebugSessionManager.ts`) [src/rizin/RizinDebugSessionManager.ts:1-50](), as well as the Cutter GUI bridge integration (`CutterBridgeClient.ts`) [src/cutter/CutterBridgeClient.ts:1-60]() [docs/reverse-engineering-tools.md:1-14]().

`GdbSessionManager` parses GDB Machine Interface (MI) outputs, handles asynchronous command turn synchronization, and enforces bounded MI record retention limits (`MAX_COMMAND_OUTPUT_RECORDS`) [src/gdb/GdbSessionManager.ts:85-135](). `RizinDebugSessionManager` governs command execution state, launch provenance, and command observation evidence [src/rizin/RizinDebugSessionManager.ts:71-124](). `CutterBridgeClient` establishes secure TCP socket connections using HMAC challenge-response authentication (`authenticatedServerNonce`) to interact with active Cutter GUI instances [src/cutter/CutterBridgeClient.ts:113-175]().

| Debug Adapter | Contract File | Transport Mechanism | Primary Target Platform |
| :--- | :--- | :--- | :--- |
| **GDB** | `src/gdb/GdbSessionManager.ts` [src/gdb/GdbSessionManager.ts:1-50]() | GDB Machine Interface (MI3/MI2) / Stdio | Linux / Embedded ELF [docs/reverse-engineering-tools.md:43-44]() |
| **Rizin** | `src/rizin/RizinDebugSessionManager.ts` [src/rizin/RizinDebugSessionManager.ts:1-50]() | Rizin Pipes / JSON-RPC over Socket | Cross-platform binaries |
| **Cutter** | `src/cutter/CutterBridgeClient.ts` [src/cutter/CutterBridgeClient.ts:25-45]() | Authenticated TCP Socket / HMAC-SHA256 | Interactive UI Synchronizers |

Sources:
- `src/gdb/GdbSessionManager.ts` [src/gdb/GdbSessionManager.ts:1-135]()
- `src/rizin/RizinDebugSessionManager.ts` [src/rizin/RizinDebugSessionManager.ts:1-124]()
- `src/cutter/CutterBridgeClient.ts` [src/cutter/CutterBridgeClient.ts:25-175]()
- `docs/reverse-engineering-tools.md` [docs/reverse-engineering-tools.md:1-50]()

---

## 4. Pwndbg and Pwntools Recorded-Crash Providers

For exploit analysis and crash debugging workflows, REA integrates Pwndbg context providers (`src/native/pwndbg/PwndbgCoreContext.ts`) and Pwntools recorded-crash parsers (`PwntoolsDecoder.ts` in `src/native/pwntools/PwntoolsDecoder.ts`). These components extract register state, stack backtraces, heap chunk summaries, and coredump metadata into canonical evidence structures using owned subprocess command wrappers and resource limit controls (`DEFAULT_PWNTOOLS_INPUT_BYTES`) [src/domain/analysisSettingDefinitions.ts:46-47]().

Sources:
- `src/domain/analysisSettingDefinitions.ts` [src/domain/analysisSettingDefinitions.ts:46-47]()
- `src/native/pwntools/PwntoolsDecoder.ts` [src/native/pwntools/PwntoolsDecoder.ts:1-50]()
- `src/native/pwndbg/PwndbgCoreContext.ts` [src/native/pwndbg/PwndbgCoreContext.ts:1-25]()

---

## 5. Process Ownership and Lifecycle Rules

Dynamic instrumentation and debugger sessions involve strict process isolation and cleanup guarantees. REA enforces process ownership rules through supervisor utilities (`ProviderProcess.js`), ownership observers (`ProcessOwnership.ts`), and isolated workspace roots (`PrivateRuntimeRoot.js`) [src/native/LldbCallTracer.ts:25-50]().

- **Process Supervision**: Spawns and tracks child processes with dedicated cancellation signals and timeout deadlines (`ProviderStartupDeadline`) [src/native/LldbCallTracer.ts:30-48]().
- **Orphan Prevention**: Ensures spawned debuggers (like `lldb` or `gdb`) and target subprocesses are terminated and reaped when observation windows elapse or parent processes exit unexpectedly.
- **Resource Containment**: FIFOs and diagnostic temporary files are contained within private runtime directories (`PrivateRuntimeRoot`) and scrubbed upon session termination.

Sources:
- `src/native/LldbCallTracer.ts` [src/native/LldbCallTracer.ts:25-50]()
- `bridge/native/rea_lldb_tracer.py` [bridge/native/rea_lldb_tracer.py:1-10]()

---

# Page: Additional Providers (Kuna, JEB, WASM, EVM, Flutter, Go/Rust)

# Additional Providers (Kuna, JEB, WASM, EVM, Flutter, Go/Rust)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/real-packet-capture.yml](.github/workflows/real-packet-capture.yml)
- [.github/workflows/real-signal-recording.yml](.github/workflows/real-signal-recording.yml)
- [THIRD_PARTY_NOTICES.md](THIRD_PARTY_NOTICES.md)
- [docs/kuna-provider.md](docs/kuna-provider.md)
- [scripts/lib/verify-wabt-cleanup.mjs](scripts/lib/verify-wabt-cleanup.mjs)
- [scripts/verify-packet-capture.mjs](scripts/verify-packet-capture.mjs)
- [scripts/verify-signal-recording.mjs](scripts/verify-signal-recording.mjs)
- [scripts/verify-wasm-artifact.mjs](scripts/verify-wasm-artifact.mjs)
- [src/application/wasm/WasmArtifactPort.ts](src/application/wasm/WasmArtifactPort.ts)
- [src/application/wasm/WasmArtifactService.test.ts](src/application/wasm/WasmArtifactService.test.ts)
- [src/application/wasm/WasmArtifactService.ts](src/application/wasm/WasmArtifactService.ts)
- [src/captures/TsharkCaptureProvider.ts](src/captures/TsharkCaptureProvider.ts)
- [src/captures/parseFieldDiscovery.ts](src/captures/parseFieldDiscovery.ts)
- [src/captures/parsePacketOutput.ts](src/captures/parsePacketOutput.ts)
- [src/config/hopperCallerScanBudget.test.ts](src/config/hopperCallerScanBudget.test.ts)
- [src/contracts/captures/captureToolContracts.ts](src/contracts/captures/captureToolContracts.ts)
- [src/contracts/signals/signalToolContracts.ts](src/contracts/signals/signalToolContracts.ts)
- [src/doctorRuntime.test.ts](src/doctorRuntime.test.ts)
- [src/doctorRuntime.ts](src/doctorRuntime.ts)
- [src/domain/analysisSearch.test.ts](src/domain/analysisSearch.test.ts)
- [src/domain/analysisView/environmentStateListQuery.test.ts](src/domain/analysisView/environmentStateListQuery.test.ts)
- [src/domain/analysisView/environmentStateListQuery.ts](src/domain/analysisView/environmentStateListQuery.ts)
- [src/domain/analysisView/pcapCaptureView.test.ts](src/domain/analysisView/pcapCaptureView.test.ts)
- [src/domain/pcap/pcapAnalysis.ts](src/domain/pcap/pcapAnalysis.ts)
- [src/domain/wasm/wasmArtifact.ts](src/domain/wasm/wasmArtifact.ts)
- [src/evm/EvmoleFailures.test.ts](src/evm/EvmoleFailures.test.ts)
- [src/evm/EvmoleFailures.ts](src/evm/EvmoleFailures.ts)
- [src/evm/EvmoleInterfaceProvider.test.ts](src/evm/EvmoleInterfaceProvider.test.ts)
- [src/evm/EvmoleInterfaceProvider.ts](src/evm/EvmoleInterfaceProvider.ts)
- [src/kuna/KunaCommand.ts](src/kuna/KunaCommand.ts)
- [src/kuna/KunaDoctor.ts](src/kuna/KunaDoctor.ts)
- [src/kuna/KunaInstallation.ts](src/kuna/KunaInstallation.ts)
- [src/kuna/KunaProjectCache.ts](src/kuna/KunaProjectCache.ts)
- [src/kuna/KunaProjectExport.ts](src/kuna/KunaProjectExport.ts)
- [src/kuna/KunaProvider.ts](src/kuna/KunaProvider.ts)
- [src/kuna/KunaProviderCapabilities.ts](src/kuna/KunaProviderCapabilities.ts)
- [src/kuna/KunaRelease.ts](src/kuna/KunaRelease.ts)
- [src/kuna/KunaSessionClient.ts](src/kuna/KunaSessionClient.ts)
- [src/native/pwntools/PwntoolsResourceLimits.ts](src/native/pwntools/PwntoolsResourceLimits.ts)
- [src/pcap/PcapCommand.ts](src/pcap/PcapCommand.ts)
- [src/pcap/PcapConfiguration.test.ts](src/pcap/PcapConfiguration.test.ts)
- [src/pcap/PcapConfiguration.ts](src/pcap/PcapConfiguration.ts)
- [src/pcap/PcapDnsWire.test.ts](src/pcap/PcapDnsWire.test.ts)
- [src/pcap/PcapDnsWire.ts](src/pcap/PcapDnsWire.ts)
- [src/pcap/PcapNativeBound.test.ts](src/pcap/PcapNativeBound.test.ts)
- [src/pcap/PcapNativeBound.ts](src/pcap/PcapNativeBound.ts)
- [src/pcap/PcapOutput.test.ts](src/pcap/PcapOutput.test.ts)
- [src/pcap/PcapOutput.ts](src/pcap/PcapOutput.ts)
- [src/pcap/PcapProvider.ts](src/pcap/PcapProvider.ts)
- [src/pcap/PcapSnapshot.ts](src/pcap/PcapSnapshot.ts)
- [src/process/ArtifactAnalysisResources.test.ts](src/process/ArtifactAnalysisResources.test.ts)
- [src/process/ArtifactAnalysisResources.ts](src/process/ArtifactAnalysisResources.ts)
- [src/process/ArtifactCommandPath.ts](src/process/ArtifactCommandPath.ts)
- [src/process/BoundedOutputExcerpt.test.ts](src/process/BoundedOutputExcerpt.test.ts)
- [src/process/BoundedOutputExcerpt.ts](src/process/BoundedOutputExcerpt.ts)
- [src/process/ExecFileBoundedOutput.test.ts](src/process/ExecFileBoundedOutput.test.ts)
- [src/process/ExecFileBoundedOutput.ts](src/process/ExecFileBoundedOutput.ts)
- [src/reference/ReferenceSourceReader.test.ts](src/reference/ReferenceSourceReader.test.ts)
- [src/signals/SigrokRecordingProvider.ts](src/signals/SigrokRecordingProvider.ts)
- [src/signals/parseDecoderDiscovery.ts](src/signals/parseDecoderDiscovery.ts)
- [src/signals/sigrokSelectorRejection.ts](src/signals/sigrokSelectorRejection.ts)
- [src/sqlite/SqliteDatabaseFailures.ts](src/sqlite/SqliteDatabaseFailures.ts)
- [src/sqlite/SqliteDatabaseInspection.ts](src/sqlite/SqliteDatabaseInspection.ts)
- [src/sqlite/SqliteDatabaseLimits.ts](src/sqlite/SqliteDatabaseLimits.ts)
- [src/sqlite/SqliteDatabaseProvider.ts](src/sqlite/SqliteDatabaseProvider.ts)
- [src/sqlite/SqliteDatabaseSnapshot.ts](src/sqlite/SqliteDatabaseSnapshot.ts)
- [src/sqlite/SqliteDatabaseSnapshotLimits.test.ts](src/sqlite/SqliteDatabaseSnapshotLimits.test.ts)
- [src/sqlite/SqliteDatabaseWorker.ts](src/sqlite/SqliteDatabaseWorker.ts)
- [src/sqlite/SqliteDatabaseWorkerExecution.ts](src/sqlite/SqliteDatabaseWorkerExecution.ts)
- [src/wasm/WabtArtifactProvider.test.ts](src/wasm/WabtArtifactProvider.test.ts)
- [src/wasm/WabtArtifactProvider.ts](src/wasm/WabtArtifactProvider.ts)
- [src/wasm/WabtComment.ts](src/wasm/WabtComment.ts)
- [src/wasm/WabtFailures.test.ts](src/wasm/WabtFailures.test.ts)
- [src/wasm/WabtFailures.ts](src/wasm/WabtFailures.ts)
- [src/wasm/WabtInterface.test.ts](src/wasm/WabtInterface.test.ts)
- [src/wasm/WabtInterface.ts](src/wasm/WabtInterface.ts)
- [src/wasm/WabtOutput.test.ts](src/wasm/WabtOutput.test.ts)
- [src/wasm/WabtOutput.ts](src/wasm/WabtOutput.ts)
- [src/wasm/WabtRelease.ts](src/wasm/WabtRelease.ts)
- [src/wasm/WabtRuntime.test.ts](src/wasm/WabtRuntime.test.ts)
- [src/wasm/WabtRuntime.ts](src/wasm/WabtRuntime.ts)
- [src/wasm/WabtString.test.ts](src/wasm/WabtString.test.ts)
- [src/wasm/WabtString.ts](src/wasm/WabtString.ts)
- [src/wasm/WabtWat.ts](src/wasm/WabtWat.ts)
- [src/wasm/WasmGlueAdapter.ts](src/wasm/WasmGlueAdapter.ts)
- [tests/acceptance/pcapOutputUtf8CliMcp.test.ts](tests/acceptance/pcapOutputUtf8CliMcp.test.ts)
- [tests/acceptance/sqliteDatabaseCli.test.ts](tests/acceptance/sqliteDatabaseCli.test.ts)
- [tests/acceptance/sqliteWorkerResourceIdentity.test.ts](tests/acceptance/sqliteWorkerResourceIdentity.test.ts)
- [tests/acceptance/tools/wabtLauncherIdentity.test.ts](tests/acceptance/tools/wabtLauncherIdentity.test.ts)
- [tests/boundary/captures/captureProvider.test.ts](tests/boundary/captures/captureProvider.test.ts)
- [tests/boundary/captures/packetOutput.test.ts](tests/boundary/captures/packetOutput.test.ts)
- [tests/boundary/cli/pcapCli.test.ts](tests/boundary/cli/pcapCli.test.ts)
- [tests/boundary/evm/evmCleanupRetry.test.ts](tests/boundary/evm/evmCleanupRetry.test.ts)
- [tests/boundary/evm/evmLimiterAvailability.test.ts](tests/boundary/evm/evmLimiterAvailability.test.ts)
- [tests/boundary/evm/evmoleInterfaceProvider.test.ts](tests/boundary/evm/evmoleInterfaceProvider.test.ts)
- [tests/boundary/filesystem/referenceSourceQueuedDirectories.test.ts](tests/boundary/filesystem/referenceSourceQueuedDirectories.test.ts)
- [tests/boundary/filesystem/wabtEnvironment.test.ts](tests/boundary/filesystem/wabtEnvironment.test.ts)
- [tests/boundary/mcp/gdbCloseDisposition.test.ts](tests/boundary/mcp/gdbCloseDisposition.test.ts)
- [tests/boundary/pcap/pcapCommand.test.ts](tests/boundary/pcap/pcapCommand.test.ts)
- [tests/boundary/pcap/pcapProvider.test.ts](tests/boundary/pcap/pcapProvider.test.ts)
- [tests/boundary/pcap/pcapProviderCancellation.test.ts](tests/boundary/pcap/pcapProviderCancellation.test.ts)
- [tests/boundary/pcap/pcapProviderCrossPlatform.test.ts](tests/boundary/pcap/pcapProviderCrossPlatform.test.ts)
- [tests/boundary/pcap/pcapRetainedView.test.ts](tests/boundary/pcap/pcapRetainedView.test.ts)
- [tests/boundary/pcap/pcapSnapshotCancellation.test.ts](tests/boundary/pcap/pcapSnapshotCancellation.test.ts)
- [tests/boundary/process/artifactFileOutcomes.test.ts](tests/boundary/process/artifactFileOutcomes.test.ts)
- [tests/boundary/process/artifactSelectedCommand.test.ts](tests/boundary/process/artifactSelectedCommand.test.ts)
- [tests/boundary/providers/kuna/fakeKuna.ts](tests/boundary/providers/kuna/fakeKuna.ts)
- [tests/boundary/providers/kuna/kunaCommandFailures.test.ts](tests/boundary/providers/kuna/kunaCommandFailures.test.ts)
- [tests/boundary/providers/kuna/kunaCommandLifetime.test.ts](tests/boundary/providers/kuna/kunaCommandLifetime.test.ts)
- [tests/boundary/providers/kuna/kunaDoctor.test.ts](tests/boundary/providers/kuna/kunaDoctor.test.ts)
- [tests/boundary/providers/kuna/kunaHashOwnerPropagation.test.ts](tests/boundary/providers/kuna/kunaHashOwnerPropagation.test.ts)
- [tests/boundary/providers/kuna/kunaIndependentDecompileMcp.test.ts](tests/boundary/providers/kuna/kunaIndependentDecompileMcp.test.ts)
- [tests/boundary/providers/kuna/kunaInstallation.test.ts](tests/boundary/providers/kuna/kunaInstallation.test.ts)
- [tests/boundary/providers/kuna/kunaProjectCache.test.ts](tests/boundary/providers/kuna/kunaProjectCache.test.ts)
- [tests/boundary/providers/kuna/kunaProvider.test.ts](tests/boundary/providers/kuna/kunaProvider.test.ts)
- [tests/boundary/providers/kuna/kunaPublicationCleanup.test.ts](tests/boundary/providers/kuna/kunaPublicationCleanup.test.ts)
- [tests/boundary/providers/kuna/kunaRunOwnership.test.ts](tests/boundary/providers/kuna/kunaRunOwnership.test.ts)
- [tests/boundary/providers/kuna/kunaSelectedCommand.test.ts](tests/boundary/providers/kuna/kunaSelectedCommand.test.ts)
- [tests/boundary/providers/kuna/kunaSessionFixture.ts](tests/boundary/providers/kuna/kunaSessionFixture.ts)
- [tests/boundary/providers/kuna/kunaSingleFunctionRuns.test.ts](tests/boundary/providers/kuna/kunaSingleFunctionRuns.test.ts)
- [tests/boundary/providers/kuna/kunaStrings.test.ts](tests/boundary/providers/kuna/kunaStrings.test.ts)
- [tests/boundary/signals/recordingProvider.test.ts](tests/boundary/signals/recordingProvider.test.ts)
- [tests/boundary/sqlite/sqliteColumnIdentity.test.ts](tests/boundary/sqlite/sqliteColumnIdentity.test.ts)
- [tests/boundary/sqlite/sqliteDatabaseCleanup.test.ts](tests/boundary/sqlite/sqliteDatabaseCleanup.test.ts)
- [tests/boundary/sqlite/sqliteDatabaseDescriptorCleanup.test.ts](tests/boundary/sqlite/sqliteDatabaseDescriptorCleanup.test.ts)
- [tests/boundary/sqlite/sqliteDatabaseFailures.test.ts](tests/boundary/sqlite/sqliteDatabaseFailures.test.ts)
- [tests/boundary/sqlite/sqliteDatabaseInspection.test.ts](tests/boundary/sqlite/sqliteDatabaseInspection.test.ts)
- [tests/boundary/sqlite/sqliteDatabaseProvider.test.ts](tests/boundary/sqlite/sqliteDatabaseProvider.test.ts)
- [tests/boundary/sqlite/sqliteDatabaseSnapshot.test.ts](tests/boundary/sqlite/sqliteDatabaseSnapshot.test.ts)
- [tests/fixtures/pcap/pcapTestTools.ts](tests/fixtures/pcap/pcapTestTools.ts)
- [tests/fixtures/sqlite/database.ts](tests/fixtures/sqlite/database.ts)
- [tests/fixtures/wasm/README.md](tests/fixtures/wasm/README.md)
- [tests/fixtures/wasm/cleanupPreload.mjs](tests/fixtures/wasm/cleanupPreload.mjs)
- [tests/fixtures/wasm/custom-names.wat](tests/fixtures/wasm/custom-names.wat)
- [tests/process-global/referenceSourceSymlinkRace.test.ts](tests/process-global/referenceSourceSymlinkRace.test.ts)

</details>



## Purpose and Scope

This page documents REA's secondary and specialized provider adapters. While core providers (such as Ghidra, Hopper, and IDA) handle standard native interactive disassembly and debugging, REA includes a modular array of additional provider adapters for niche binaries, virtual machines, web assembly, bytecode decompilers, application builds, and capture signals. Specifically, this page covers:
- **Kuna**: Static decompiler session client and project reader (`[src/kuna/KunaSessionClient.ts:1-177]`, `[src/kuna/KunaProjectCache.ts:1-66]()`).
- **JEB**: Model Context Protocol (MCP) connection bridge and provider (`[src/jeb/JebMcpConnection.ts:1-50]()`, `[src/jeb/JebProvider.ts:1-40]()`).
- **WASM (WABT)**: WebAssembly artifact provider (`[src/wasm/WabtArtifactProvider.ts:1-170]`).
- **EVM (evmole)**: Ethereum Virtual Machine interface adapter (`[src/evm/EvmoleInterfaceProvider.ts:1-182]`).
- **Flutter**: Build and artifact inspector provider (`[src/flutter/FlutterBuildProvider.ts:1-30]()`).
- **Go/Rust & Capture Adapters**: Binary command integrations, SQLite stores, and network/signal capture handlers (`[src/go/GoBinaryImage.ts:1-50]()`, `[src/signals/SigrokRecordingProvider.ts:1-122]`, `[src/pcap/PcapProvider.ts:1-217]`).

Sources: `[src/kuna/KunaSessionClient.ts:1-177]()`, `[src/kuna/KunaProjectCache.ts:1-66]()`, `[src/jeb/JebMcpConnection.ts:1-50]()`, `[src/wasm/WabtArtifactProvider.ts:1-170]()`, `[src/evm/EvmoleInterfaceProvider.ts:1-182]()`, `[src/flutter/FlutterBuildProvider.ts:1-30]()`, `[src/signals/SigrokRecordingProvider.ts:1-122]()`, `[src/pcap/PcapProvider.ts:1-217]()`

---

## 1. Kuna Static Decompiler Provider

[Kuna](https://github.com/Noelo-Lab/kuna) is an Apache-2.0 static decompiler integrated into REA via `KunaProvider` and `KunaSessionClient`. Kuna is purely static: it reads selected ELF or thin Mach-O executables and never executes target code `[docs/kuna-provider.md:3-5]()`.

### Session Architecture and Project Exports

When an analysis session starts with Kuna, REA manages execution through a background process lifecycle implemented in `[src/kuna/KunaSessionClient.ts:1-177]`. The session checks for a cached project export based on the target binary's SHA-256, the `kuna` executable's SHA-256, its version, and concurrency settings (`--jobs`) `[docs/kuna-provider.md:44]`.

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        Client["KunaSessionClient"]
        Cache["KunaProjectCache"]
        Reader["KunaProjectReader"]
        Launcher["KunaCommand"]
    end

    Start["OpenBinaryRequest"] --> CheckCache{"ExportCached"}
    CheckCache -- "Warm" --> Reader
    CheckCache -- "Cold" --> Launcher
    Launcher --> Background["kuna decompile-project"]
    Background --> Cache
    Cache --> Reader
    Reader --> Client
```
*Figure 1: Kuna Session Architecture bridging request lifecycles to project cache and readers.*

Sources: `[src/kuna/KunaSessionClient.ts:1-177]()`, `[docs/kuna-provider.md:1-50]`, `[src/kuna/KunaProjectCache.ts:1-66]()`

---

## 2. JEB MCP Connection & Provider

The JEB decompiler integration uses an MCP (Model Context Protocol) connection layer to bridge REA tool requests with a running or spawned JEB analysis instance `[src/jeb/JebMcpConnection.ts:1-50]()`. 

Configuration isolation ensures that JEB-specific timeouts (`REA_JEB_MCP_TIMEOUT_MS`) do not disrupt general CLI or MCP server bootstrap `[src/config/parseConfig.ts:43-103]()`. The configuration parser extracts `REA_JEB_MCP_TIMEOUT_MS` at an isolated composition boundary before forwarding general environment values to `parseEnvironment` `[src/config/environment.ts:81-100]()`.

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        Env["parseConfig"]
        Timeout["parseJebMcpTimeoutMs"]
        Conn["JebMcpConnection"]
        Prov["JebProvider"]
    end

    Env --> Timeout
    Timeout -->|"REA_JEB_MCP_TIMEOUT_MS"| Conn
    Conn --> Prov
    Prov -->|"ToolRequest"| MCP["JebMcpServer"]
```
*Figure 2: JEB configuration isolation and connection flow.*

Sources: `[src/config/parseConfig.ts:43-103]()`, `[src/config/environment.ts:81-100]()`, `[src/jeb/JebMcpConnection.ts:1-50]`, `[src/jeb/JebProvider.ts:1-40]`

---

## 3. WABT WASM Artifact Provider

The WebAssembly artifact provider (`WabtArtifactProvider`) uses WABT (The WebAssembly Binary Toolkit) command-line utilities (`wasm-validate`, `wasm-objdump`, `wasm2wat`) to inspect, validate, and parse `.wasm` modules and their custom sections `[src/wasm/WabtArtifactProvider.ts:1-111]()`, `[docs/wasm-artifacts.md:3-38]()`.

### Resource Safety and Process Execution

`WabtArtifactProvider` interacts with temporary file leases via `PrivateRuntimeRoot` to prevent handle leaks and clean up scratch workspaces even when child executions time out or are cancelled `[src/wasm/WabtArtifactProvider.ts:95-170]()`, `[src/wasm/WabtArtifactProvider.test.ts:105-146]()`.

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        WabtProv["WabtArtifactProvider"]
        Root["PrivateRuntimeRoot"]
        Output["parseWabtOutput"]
    end

    WabtProv --> Root
    Root -->|"LeasedTempWorkspace"| Tool["wasm-objdump / wasm2wat"]
    Tool --> Output
    Output -->|"ParsedSections"| WabtProv
```
*Figure 3: WABT execution and output parsing architecture.*

Sources: `[src/wasm/WabtArtifactProvider.ts:1-170]()`, `[src/wasm/WabtArtifactProvider.test.ts:105-146]()`, `[docs/wasm-artifacts.md:1-44]()`

---

## 4. Evmole EVM Interface Adapter

The `EvmoleInterfaceProvider` (`[src/evm/EvmoleInterfaceProvider.ts:1-182]()`) provides static analysis and signature extraction for Ethereum Virtual Machine (EVM) bytecode. It parses raw bytecode payloads, recovers function selectors, storage layouts, and interface ABIs without executing state transactions.

```mermaid
graph TD
    subgraph CodeEntitySpace ["Code Entity Space"]
        Prov["EvmoleInterfaceProvider"]
        Limiter["selectEvmLimiter"]
        Adapter["EvmoleInterfaceAdapter"]
    end

    Prov --> Limiter
    Limiter -->|"prlimit / CPU bounds"| Exec["runOwnedCommand"]
    Exec --> Adapter
    Adapter -->|"evmInterfaceSchema"| Res["AnalysisExecution"]
```
*Figure 4: Evmole EVM interface inspection flow.*

Sources: `[src/evm/EvmoleInterfaceProvider.ts:1-182]()`, `[tests/boundary/evm/evmoleInterfaceProvider.test.ts:35-91]()`

---

## 5. Flutter Build Provider & Go/Rust Binary Commands

The Flutter build provider (`[src/flutter/FlutterBuildProvider.ts:1-30]()`) inspects Flutter application packages, asset bundles, and compiled snapshot binaries (`App.framework`, `kernel_blob.bin`, `snapshot_blob.bin`). It works alongside companion binary command wrappers for compiled Go and Rust binaries which parse symbol tables, metadata sections, and panic structures (`[src/go/GoBinaryImage.ts:1-50]()`).

Sources: `[src/flutter/FlutterBuildProvider.ts:1-30]()`, `[src/go/GoBinaryImage.ts:1-50]()`

---

## 6. SQLite, Signal, and PCAP Capture Adapters

REA incorporates auxiliary database and capture adapters for specialized investigation streams:
- **SQLite Adapters**: Used for local state caching, evidence ledgers, and structured application storage inspection (`[src/sqlite/SqliteDatabaseProvider.ts:1-50]()`).
- **Signal & PCAP Captures**: Network and inter-process communication capture adapters process historical HAR/qlog streams, mitmproxy integrations, and packet capture files (`.pcap`) to reconstruct web and native runtime observations (`[src/signals/SigrokRecordingProvider.ts:1-122]()`, `[src/pcap/PcapProvider.ts:1-217]()`).

Sources: `[src/sqlite/SqliteDatabaseProvider.ts:1-50]()`, `[src/signals/SigrokRecordingProvider.ts:1-122]()`, `[src/pcap/PcapProvider.ts:1-217]()`

---

# Page: Specialized Format Inspectors (GPU, IL2CPP, Python, Models, Binary Diagnostics)

# Specialized Format Inspectors (GPU, IL2CPP, Python, Models, Binary Diagnostics)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/gpu-code-objects.md](docs/gpu-code-objects.md)
- [docs/guides/native/native-initializers.md](docs/guides/native/native-initializers.md)
- [docs/il2cpp-metadata.md](docs/il2cpp-metadata.md)
- [docs/pe-certificates.md](docs/pe-certificates.md)
- [docs/pe-imports.md](docs/pe-imports.md)
- [docs/python-pyc.md](docs/python-pyc.md)
- [docs/specs/native/native-initializers/spec.md](docs/specs/native/native-initializers/spec.md)
- [src/application/binaryDiagnostics/PeCertificatesService.test.ts](src/application/binaryDiagnostics/PeCertificatesService.test.ts)
- [src/application/binaryDiagnostics/PeCertificatesService.ts](src/application/binaryDiagnostics/PeCertificatesService.ts)
- [src/application/binaryDiagnostics/PeImportsService.ts](src/application/binaryDiagnostics/PeImportsService.ts)
- [src/application/binaryDiagnostics/PeLoadConfigService.ts](src/application/binaryDiagnostics/PeLoadConfigService.ts)
- [src/application/il2cpp/Il2cppMetadataService.test.ts](src/application/il2cpp/Il2cppMetadataService.test.ts)
- [src/application/il2cpp/Il2cppMetadataService.ts](src/application/il2cpp/Il2cppMetadataService.ts)
- [src/application/python/PythonPycPort.ts](src/application/python/PythonPycPort.ts)
- [src/application/python/PythonPycService.test.ts](src/application/python/PythonPycService.test.ts)
- [src/application/python/PythonPycService.ts](src/application/python/PythonPycService.ts)
- [src/artifacts/pyinstaller/CArchive.fixture.ts](src/artifacts/pyinstaller/CArchive.fixture.ts)
- [src/artifacts/pyinstaller/MarshalSubset.test.ts](src/artifacts/pyinstaller/MarshalSubset.test.ts)
- [src/artifacts/pyinstaller/MarshalSubset.ts](src/artifacts/pyinstaller/MarshalSubset.ts)
- [src/artifacts/pyinstaller/PyInstallerBoundaries.test.ts](src/artifacts/pyinstaller/PyInstallerBoundaries.test.ts)
- [src/artifacts/pyinstaller/PyInstallerMemberStream.ts](src/artifacts/pyinstaller/PyInstallerMemberStream.ts)
- [src/cli/androidCommands.ts](src/cli/androidCommands.ts)
- [src/cli/erlangCommands.ts](src/cli/erlangCommands.ts)
- [src/cli/options.ts](src/cli/options.ts)
- [src/cli/pythonPycCommands.ts](src/cli/pythonPycCommands.ts)
- [src/compression/NodeCodecResult.ts](src/compression/NodeCodecResult.ts)
- [src/contracts/il2cpp/il2cppToolContracts.ts](src/contracts/il2cpp/il2cppToolContracts.ts)
- [src/contracts/python/pythonPycToolContracts.ts](src/contracts/python/pythonPycToolContracts.ts)
- [src/domain/analysisView/il2cppMetadataView.test.ts](src/domain/analysisView/il2cppMetadataView.test.ts)
- [src/domain/analysisView/il2cppMetadataView.ts](src/domain/analysisView/il2cppMetadataView.ts)
- [src/domain/analysisView/nativeExportsView.ts](src/domain/analysisView/nativeExportsView.ts)
- [src/domain/analysisView/pythonPycView.ts](src/domain/analysisView/pythonPycView.ts)
- [src/domain/apkSignature/apkV1SignatureBlock.test.ts](src/domain/apkSignature/apkV1SignatureBlock.test.ts)
- [src/domain/apkSignature/apkV1SignatureBlock.ts](src/domain/apkSignature/apkV1SignatureBlock.ts)
- [src/domain/asn1Ber.ts](src/domain/asn1Ber.ts)
- [src/domain/il2cpp/il2cppMetadata.ts](src/domain/il2cpp/il2cppMetadata.ts)
- [src/domain/native/nativeExports.ts](src/domain/native/nativeExports.ts)
- [src/domain/native/peCertificates.ts](src/domain/native/peCertificates.ts)
- [src/domain/peOptionalHeader.test.ts](src/domain/peOptionalHeader.test.ts)
- [src/domain/peOptionalHeader.ts](src/domain/peOptionalHeader.ts)
- [src/domain/python/marshalUtf8.test.ts](src/domain/python/marshalUtf8.test.ts)
- [src/domain/python/marshalUtf8.ts](src/domain/python/marshalUtf8.ts)
- [src/domain/python/pythonBytecodeIdentity.ts](src/domain/python/pythonBytecodeIdentity.ts)
- [src/domain/python/pythonPyc.test.ts](src/domain/python/pythonPyc.test.ts)
- [src/domain/python/pythonPyc.ts](src/domain/python/pythonPyc.ts)
- [src/domain/windowsNativeArtifact.test.ts](src/domain/windowsNativeArtifact.test.ts)
- [src/domain/windowsNativeArtifact.ts](src/domain/windowsNativeArtifact.ts)
- [src/go/GoBinaryImage.ts](src/go/GoBinaryImage.ts)
- [src/go/GoBuildInfoSearch.ts](src/go/GoBuildInfoSearch.ts)
- [src/gpu/AmdGpuTarget.ts](src/gpu/AmdGpuTarget.ts)
- [src/gpu/ClangOffloadBundle.ts](src/gpu/ClangOffloadBundle.ts)
- [src/gpu/CudaFatbinary.ts](src/gpu/CudaFatbinary.ts)
- [src/gpu/CudaInfo.test.ts](src/gpu/CudaInfo.test.ts)
- [src/gpu/CudaInfo.ts](src/gpu/CudaInfo.ts)
- [src/gpu/GpuElfKernels.ts](src/gpu/GpuElfKernels.ts)
- [src/gpu/GpuInventory.test.ts](src/gpu/GpuInventory.test.ts)
- [src/gpu/GpuInventory.ts](src/gpu/GpuInventory.ts)
- [src/gpu/GpuObject.ts](src/gpu/GpuObject.ts)
- [src/gpu/GpuPayloadCodec.test.ts](src/gpu/GpuPayloadCodec.test.ts)
- [src/gpu/GpuPayloadCodec.ts](src/gpu/GpuPayloadCodec.ts)
- [src/gpu/PtxKernels.test.ts](src/gpu/PtxKernels.test.ts)
- [src/gpu/PtxKernels.ts](src/gpu/PtxKernels.ts)
- [src/il2cpp/Il2cppBinaryFile.ts](src/il2cpp/Il2cppBinaryFile.ts)
- [src/il2cpp/Il2cppBinaryFormat.ts](src/il2cpp/Il2cppBinaryFormat.ts)
- [src/il2cpp/Il2cppBinaryImage.ts](src/il2cpp/Il2cppBinaryImage.ts)
- [src/il2cpp/Il2cppBinaryRegistration.ts](src/il2cpp/Il2cppBinaryRegistration.ts)
- [src/il2cpp/Il2cppBinaryTypes.ts](src/il2cpp/Il2cppBinaryTypes.ts)
- [src/il2cpp/Il2cppGhidraSeedWriter.ts](src/il2cpp/Il2cppGhidraSeedWriter.ts)
- [src/il2cpp/Il2cppMetadataFile.ts](src/il2cpp/Il2cppMetadataFile.ts)
- [src/il2cpp/Il2cppMetadataFormat.ts](src/il2cpp/Il2cppMetadataFormat.ts)
- [src/il2cpp/Il2cppMetadataMembers.ts](src/il2cpp/Il2cppMetadataMembers.ts)
- [src/il2cpp/Il2cppMetadataProvider.ts](src/il2cpp/Il2cppMetadataProvider.ts)
- [src/il2cpp/Il2cppMetadataV108.ts](src/il2cpp/Il2cppMetadataV108.ts)
- [src/native/exports/NativeExportParser.test.ts](src/native/exports/NativeExportParser.test.ts)
- [src/native/exports/NativeExportParser.ts](src/native/exports/NativeExportParser.ts)
- [src/native/exports/NativeExportsView.test.ts](src/native/exports/NativeExportsView.test.ts)
- [src/native/initializers/ElfInitializerRelocationCoverage.test.ts](src/native/initializers/ElfInitializerRelocationCoverage.test.ts)
- [src/native/initializers/ElfInitializerSymbols.ts](src/native/initializers/ElfInitializerSymbols.ts)
- [src/native/initializers/ElfInitializers.ts](src/native/initializers/ElfInitializers.ts)
- [src/native/initializers/NativeInitializers.fixture.ts](src/native/initializers/NativeInitializers.fixture.ts)
- [src/native/initializers/NativeInitializersParsers.test.ts](src/native/initializers/NativeInitializersParsers.test.ts)
- [src/native/metadata/BinaryContainer.ts](src/native/metadata/BinaryContainer.ts)
- [src/native/metadata/ElfImage.ts](src/native/metadata/ElfImage.ts)
- [src/native/metadata/ElfPointerRelocations.test.ts](src/native/metadata/ElfPointerRelocations.test.ts)
- [src/native/metadata/ElfPointerRelocations.ts](src/native/metadata/ElfPointerRelocations.ts)
- [src/native/metadata/NativeSectionDirectory.ts](src/native/metadata/NativeSectionDirectory.ts)
- [src/native/metadata/PeImage.test.ts](src/native/metadata/PeImage.test.ts)
- [src/native/metadata/PeImage.ts](src/native/metadata/PeImage.ts)
- [src/native/pe/PeCertificateAsn1.ts](src/native/pe/PeCertificateAsn1.ts)
- [src/native/pe/PeCertificateParser.test.ts](src/native/pe/PeCertificateParser.test.ts)
- [src/native/pe/PeCertificateParser.ts](src/native/pe/PeCertificateParser.ts)
- [src/native/pe/PeCertificates.fixture.ts](src/native/pe/PeCertificates.fixture.ts)
- [src/native/pe/PeCertificatesProvider.test.ts](src/native/pe/PeCertificatesProvider.test.ts)
- [src/native/pe/PeImportParser.test.ts](src/native/pe/PeImportParser.test.ts)
- [src/native/pe/PeImportParser.ts](src/native/pe/PeImportParser.ts)
- [src/native/pe/pefileImphash.ts](src/native/pe/pefileImphash.ts)
- [src/python/PythonPyc.fixture.ts](src/python/PythonPyc.fixture.ts)
- [src/python/PythonPycBytecodeEquality.ts](src/python/PythonPycBytecodeEquality.ts)
- [src/python/PythonPycParser.test.ts](src/python/PythonPycParser.test.ts)
- [src/python/PythonPycParser.ts](src/python/PythonPycParser.ts)
- [src/server/registerErlangTools.ts](src/server/registerErlangTools.ts)
- [src/server/registerPythonPycTool.ts](src/server/registerPythonPycTool.ts)
- [tests/acceptance/applications/nativeExportsDynamicSegment.test.ts](tests/acceptance/applications/nativeExportsDynamicSegment.test.ts)
- [tests/acceptance/applications/nativeExportsOrdinalSlots.test.ts](tests/acceptance/applications/nativeExportsOrdinalSlots.test.ts)
- [tests/acceptance/applications/nativeExportsVersionRequirements.test.ts](tests/acceptance/applications/nativeExportsVersionRequirements.test.ts)
- [tests/acceptance/gpuCodeObjectsCli.test.ts](tests/acceptance/gpuCodeObjectsCli.test.ts)
- [tests/acceptance/il2cppMetadataCli.test.ts](tests/acceptance/il2cppMetadataCli.test.ts)
- [tests/acceptance/il2cppStructuralExtentsCli.test.ts](tests/acceptance/il2cppStructuralExtentsCli.test.ts)
- [tests/acceptance/nativeInitializersCli.test.ts](tests/acceptance/nativeInitializersCli.test.ts)
- [tests/acceptance/peCertificatesCli.test.ts](tests/acceptance/peCertificatesCli.test.ts)
- [tests/acceptance/peImportsCli.test.ts](tests/acceptance/peImportsCli.test.ts)
- [tests/acceptance/pythonPycCli.test.ts](tests/acceptance/pythonPycCli.test.ts)
- [tests/boundary/cli/cliIntegerArguments.test.ts](tests/boundary/cli/cliIntegerArguments.test.ts)
- [tests/boundary/cli/emptyArtifactBundleTargetCli.test.ts](tests/boundary/cli/emptyArtifactBundleTargetCli.test.ts)
- [tests/boundary/cli/emptyLocalTargetAdmission.test.ts](tests/boundary/cli/emptyLocalTargetAdmission.test.ts)
- [tests/boundary/cli/il2cppSharedSuffixNames.test.ts](tests/boundary/cli/il2cppSharedSuffixNames.test.ts)
- [tests/boundary/filesystem/nativeExports.test.ts](tests/boundary/filesystem/nativeExports.test.ts)
- [tests/boundary/go/goBinaryImage.test.ts](tests/boundary/go/goBinaryImage.test.ts)
- [tests/boundary/gpu/codeObjects.test.ts](tests/boundary/gpu/codeObjects.test.ts)
- [tests/boundary/il2cpp/il2cppBinaryFile.test.ts](tests/boundary/il2cpp/il2cppBinaryFile.test.ts)
- [tests/boundary/il2cpp/il2cppMappingOwnership.test.ts](tests/boundary/il2cpp/il2cppMappingOwnership.test.ts)
- [tests/boundary/il2cpp/il2cppMetadataFile.test.ts](tests/boundary/il2cpp/il2cppMetadataFile.test.ts)
- [tests/boundary/il2cpp/il2cppMetadataProvider.test.ts](tests/boundary/il2cpp/il2cppMetadataProvider.test.ts)
- [tests/boundary/il2cpp/il2cppMetadataStructuralExtents.test.ts](tests/boundary/il2cpp/il2cppMetadataStructuralExtents.test.ts)
- [tests/boundary/mcp/peCertificatesMcp.test.ts](tests/boundary/mcp/peCertificatesMcp.test.ts)
- [tests/boundary/mcp/pythonPycMcp.test.ts](tests/boundary/mcp/pythonPycMcp.test.ts)
- [tests/boundary/process/gpuDescriptorPressure.test.ts](tests/boundary/process/gpuDescriptorPressure.test.ts)
- [tests/boundary/process/windowsNativeArtifactVerifier.test.ts](tests/boundary/process/windowsNativeArtifactVerifier.test.ts)
- [tests/fixtures/apkSignature/v1SignatureBlock.ts](tests/fixtures/apkSignature/v1SignatureBlock.ts)
- [tests/fixtures/binaryDiagnostics/nativeExports.ts](tests/fixtures/binaryDiagnostics/nativeExports.ts)
- [tests/fixtures/gpu/codeObjects.ts](tests/fixtures/gpu/codeObjects.ts)
- [tests/fixtures/gpu/descriptorPressure.mjs](tests/fixtures/gpu/descriptorPressure.mjs)
- [tests/fixtures/il2cpp/binary.ts](tests/fixtures/il2cpp/binary.ts)
- [tests/fixtures/windowsNativeArtifact.ts](tests/fixtures/windowsNativeArtifact.ts)

</details>



### Purpose and Scope
This section covers format-specific inspectors embedded directly within REA that analyze specialized container and serialization formats without depending on external tools (such as Hopper, Ghidra, or IDA). These inspectors provide structured programmatic analysis, evidence recording, and CLI/MCP support for GPU code objects (CUDA, PTX, CUBIN, HIP, CCOB), Unity IL2CPP metadata and binary linking, Python `.pyc` bytecode serialization, machine learning model files (GGUF, Safetensors), and offline native binary diagnostics (PE/ELF exports, resources, load config, Authenticode certificates, and ELF notes).

Sources: `docs/binary-diagnostics.md:1-7` [docs/binary-diagnostics.md](), `docs/il2cpp-metadata.md:1-9` [docs/il2cpp-metadata.md](), `tests/acceptance/gpuCodeObjectsCli.test.ts:30-70` [tests/acceptance/gpuCodeObjectsCli.test.ts]()

---

## 1. GPU Code Objects & Bundles (PTX, CUBIN, HIP, CCOB)

The GPU inspection subsystem parses binary artifacts to discover embedded device code objects, kernels, and metadata without launching GPU runtimes or invoking vendor toolchains (`nvcc`, `hipcc`). It supports standalone CUDA fatbins, CUBIN objects, PTX assembly texts, and Clang offload bundles including Clang Code Object Bundles (`CCOB` v1–v3) [tests/acceptance/gpuCodeObjectsCli.test.ts:30-70]().

### Implementation and Data Flow
The provider `GpuCodeObjectsProvider` analyzes input buffers through inventory discovery and clang offload parsing. When analyzing PTX source text, `tokens()` in `src/gpu/PtxKernels.ts` streams token sequences while tracking byte coordinates, comments, and strings.

```mermaid
graph TD
    Input["Binary Artifact Path"] --> Provider["GpuCodeObjectsProvider"]
    Provider --> Inv["GpuInventory Discovery"]
    Inv -->|CUDA Fatbin| CudaParser["CUDA / CUBIN Parser"]
    Inv -->|HIP Bundle| HipParser["ClangOffloadBundle / CCOB"]
    Inv -->|ELF Notes| ElfKernel["GpuElfKernels"]
    CudaParser --> Kernels["Kernel Metadata & Parameters"]
    HipParser --> Kernels
    ElfKernel --> Kernels
    Kernels --> Evidence["Evidence Ledger Output"]

    subgraph "Code Entity Space"
        Provider
        Inv
        CudaParser
        HipParser
        ElfKernel
    end
```
*Figure 1: GPU code object discovery and kernel inspection pipeline.*

Sources: `src/gpu/PtxKernels.ts:11-77` [src/gpu/PtxKernels.ts](), `tests/acceptance/gpuCodeObjectsCli.test.ts:30-70` [tests/acceptance/gpuCodeObjectsCli.test.ts]()

### Key Classes and Functions
- `GpuCodeObjectsProvider`: Main driver class handling inspection requests and object buffering [tests/acceptance/gpuCodeObjectsCli.test.ts:30-70]().
- `tokens(text: string)`: Generator in `src/gpu/PtxKernels.ts` that iterates through PTX source tokens, accounting for multiline comments and escaped string literals [src/gpu/PtxKernels.ts:11-77]().
- `registerDeclaration(next)`: Parses PTX register declarations and type qualifiers [src/gpu/PtxKernels.ts:105-154]().

Sources: `src/gpu/PtxKernels.ts:11-154` [src/gpu/PtxKernels.ts](), `tests/acceptance/gpuCodeObjectsCli.test.ts:30-70` [tests/acceptance/gpuCodeObjectsCli.test.ts]()

---

## 2. IL2CPP Metadata & Binary Linking

The IL2CPP metadata inspector decodes Unity `global-metadata.dat` files across versions 24, 27, 29, 31, and 39 [docs/il2cpp-metadata.md:1-11](). It extracts assembly images, type definitions, method tables, nested members, and literal strings. When supplied with a native binary (`binary_path`), it correlates metadata tokens with native code addresses via `linkIl2cppBinary` [docs/il2cpp-metadata.md:1-22](), [tests/boundary/il2cpp/il2cppBinaryFile.test.ts:8-55]().

### Implementation and Data Flow
Metadata tables are parsed into memory, allowing targeted queries by collection (e.g., `types`, `methods`, `parameters`, `string_literals`). The binary linker correlates `CodeGenModule` structures and registration pointers through `openImageSteps` to map metadata method tokens to virtual addresses (`rva`) in ELF, Mach-O, or PE binaries [tests/boundary/il2cpp/il2cppBinaryFile.test.ts:96-128](), [src/il2cpp/Il2cppBinaryImage.ts:100-201]().

```mermaid
graph TD
    MetaFile["global-metadata.dat"] --> MetadataProvider["Il2cppMetadataProvider"]
    BinaryFile["Native Binary ELF/Mach-O/PE"] --> OpenImg["openImageSteps"]
    OpenImg --> BinaryLinker["linkIl2cppBinary"]
    MetadataProvider --> MetadataFacts["Metadata Record Tables"]
    MetadataFacts --> BinaryLinker
    BinaryLinker --> MethodAddresses["Resolved Method Addresses & RVAs"]
    MethodAddresses --> AnalysisView["Analysis View & Evidence"]

    subgraph "Code Entity Space"
        MetadataProvider
        OpenImg
        BinaryLinker
        MethodAddresses
    end
```
*Figure 2: IL2CPP metadata parsing and native binary linking flow bridging natural language collections to code symbols.*

Sources: `docs/il2cpp-metadata.md:1-25` [docs/il2cpp-metadata.md](), `tests/boundary/il2cpp/il2cppBinaryFile.test.ts:8-53` [tests/boundary/il2cpp/il2cppBinaryFile.test.ts](), `src/il2cpp/Il2cppBinaryImage.ts:100-201` [src/il2cpp/Il2cppBinaryImage.ts]()

### Key Classes and Functions
- `linkIl2cppBinary(...)`: Core function in `src/il2cpp/Il2cppBinaryFile.ts` that binds metadata tokens to native function pointers using image registration headers [tests/boundary/il2cpp/il2cppBinaryFile.test.ts:8-53]().
- `readIl2cppMetadataForLinking(...)`: Prepares metadata heaps and type tables for address resolution [tests/boundary/il2cpp/il2cppBinaryFile.test.ts:40-42]().
- `openImageSteps(...)`: Generator in `src/il2cpp/Il2cppBinaryImage.ts` that validates and maps container architectures for binary correlation [src/il2cpp/Il2cppBinaryImage.ts:100-201]().

Sources: `tests/boundary/il2cpp/il2cppBinaryFile.test.ts:8-53` [tests/boundary/il2cpp/il2cppBinaryFile.test.ts](), `src/il2cpp/Il2cppBinaryImage.ts:100-201` [src/il2cpp/Il2cppBinaryImage.ts](), `docs/il2cpp-metadata.md:1-35` [docs/il2cpp-metadata.md]()

---

## 3. Python `.pyc` Bytecode and Marshal Parsing

Python compiled bytecode files (`.pyc`) are parsed statically via `parsePythonPyc` in `src/python/PythonPycParser.ts` [src/python/PythonPycParser.ts:201-209](). The inspector reads CPython header structures (magic numbers, timestamps/hash-based identifiers) and decodes the marshaled code object graph without executing the bytecode.

### Implementation and Data Flow
- **Marshal Decoding:** Handles CPython marshal type markers (e.g., `TYPE_CODE`, `TYPE_TUPLE`, `TYPE_INT64`, `TYPE_UNICODE`). Signed 64-bit integers and specialized string/unicode representations are decoded into structured domain objects [tests/acceptance/pythonPycCli.test.ts:40-69]().
- **Bytecode & Inline Caches:** Analyzes instruction streams, variable tables, and magic-specific inline cache widths across Python versions 3.7 through 3.13 [tests/acceptance/pythonPycCli.test.ts:146-160]().

```mermaid
graph TD
    PycFile["Python .pyc File"] --> Header["observePythonBytecodePrefix"]
    Header --> Parser["parsePythonPyc Marshal Graph Decoder"]
    Parser --> Codes["Code Objects"]
    Parser --> Consts["Constants & Tuples"]
    Parser --> Bytecode["Bytecode & Caches"]

    subgraph "Code Entity Space"
        Parser
        Codes
        Consts
        Bytecode
    end
```
*Figure 3: Python .pyc inspection and marshal graph decoding pipeline.*

Sources: `src/python/PythonPycParser.ts:1-209` [src/python/PythonPycParser.ts](), `tests/acceptance/pythonPycCli.test.ts:40-177` [tests/acceptance/pythonPycCli.test.ts]()

### Key Functions
- `parsePythonPyc(...)`: Primary entry point defined in `src/python/PythonPycParser.ts` for inspecting pyc containers [src/python/PythonPycParser.ts:201-205]().
- `fastLocalCount(...)`: Counts local variables according to CPython 3.11+ validation rules [src/python/PythonPycParser.ts:178-185]().

Sources: `src/python/PythonPycParser.ts:178-205` [src/python/PythonPycParser.ts]()

---

## 4. Model File Artifacts (GGUF & Safetensors)

Model artifacts (`.gguf` v2/v3 and `.safetensors`) are inspected via model artifact parsers. Detection relies entirely on file header contents and magic bytes rather than file extensions.

### Hashing and Read Modes
- **Header Mode (`hash: "header"`):** Reads only the metadata dictionary and tensor directory. Computes a header SHA-256 digest while bypassing heavy weight tensor streaming.
- **Full Mode (`hash: "full"`):** Streams remaining file bytes through SHA-256, generating full file digests and evidence subjects.

Sources: `docs/model-artifacts.md:1-46` [docs/model-artifacts.md]()

| Artifact Format | Detection Mechanism | Key Parsers | Metadata Scope |
| --------------- | ------------------- | ----------- | -------------- |
| **GGUF (v2/v3)** | Magic bytes `GGUF` & byte-order tags | `src/model/GgufHeader.ts` | Architecture parameters, tensors, quantization types (Q8_1, K-quants) |
| **Safetensors** | JSON header prefixed by u64 length | `src/model/SafetensorsHeader.ts` | Tensor metadata, dtypes, shape dimensions, data offsets |

Sources: `docs/model-artifacts.md:1-108` [docs/model-artifacts.md]()

---

## 5. Native Binary Diagnostics (PE/ELF Exports, Resources, Load Config, Certificates)

Offline binary diagnostics provide deep inspection of native binary layouts, export tables, resources, load configuration structures, Authenticode certificate tables, and ELF notes without requiring an active Hopper, Ghidra, or IDA session [docs/binary-diagnostics.md:1-7](), [src/native/pe/PeCertificateParser.test.ts:44-76]().

### Key Modules and Parsers
- **Exports:** `NativeExportParser.ts` parses PE export directories (ordinals, functions, forwarders) and ELF dynamic export symbols via `parseNativeExports` [src/native/exports/NativeExportParser.ts:109-195](), [src/native/exports/NativeExportParser.test.ts:21-24]().
- **Certificates & Authenticode:** `PeCertificateParser.ts` and `PeCertificateAsn1.ts` decode PE attribute certificate tables, PKCS#7 signed data envelopes, X.509 certificates, and ASN.1 structures using `readAsn1` [src/native/pe/PeCertificateParser.test.ts:44-76](), [src/native/pe/PeCertificateAsn1.ts:58-82]().
- **Resources & Load Configuration:** PE resource trees and load configuration directories (SEH, Guard CF, CET shadows) are parsed via dedicated metadata parsers.
- **Section Directories:** `NativeSectionDirectory.ts` yields program headers, section tables via `readElfSectionDirectory`, and ELF string tables [src/native/metadata/NativeSectionDirectory.ts:129-150]().

```mermaid
graph TD
    Binary["Native Binary PE / ELF"] --> SectionDir["readElfSectionDirectory"]
    SectionDir -->|PE Format| PeParser["parsePeExports / PeCertificateParser"]
    SectionDir -->|ELF Format| ElfParser["readElfTableDeclarations / readElfSymbol"]
    PeParser --> ExportInv["NativeExports Inventory"]
    PeParser --> CertParser["readAsn1 / PKCS#7 Decoder"]
    ElfParser --> ExportInv

    subgraph "Code Entity Space"
        SectionDir
        PeParser
        ElfParser
        ExportInv
        CertParser
    end
```
*Figure 4: Native binary diagnostics, export parsing, and certificate extraction flow referencing concrete parser functions.*

Sources: `docs/binary-diagnostics.md:1-15` [docs/binary-diagnostics.md](), `src/native/exports/NativeExportParser.ts:109-195` [src/native/exports/NativeExportParser.ts](), `src/native/pe/PeCertificateParser.test.ts:44-76` [src/native/pe/PeCertificateParser.test.ts](), `src/native/pe/PeCertificateAsn1.ts:58-82` [src/native/pe/PeCertificateAsn1.ts](), `src/native/metadata/NativeSectionDirectory.ts:129-150` [src/native/metadata/NativeSectionDirectory.ts]()

---

# Page: Windows Forensics: NTFS MFT and USN Journal

# Windows Forensics: NTFS MFT and USN Journal

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/native/ntfs-metadata.md](docs/guides/native/ntfs-metadata.md)
- [docs/specs/native/ntfs-mft/plan.md](docs/specs/native/ntfs-mft/plan.md)
- [docs/specs/native/ntfs-mft/spec.md](docs/specs/native/ntfs-mft/spec.md)
- [docs/specs/native/ntfs-mft/tasks.md](docs/specs/native/ntfs-mft/tasks.md)
- [docs/verification/ntfs-journal-paging-2026-11-11.md](docs/verification/ntfs-journal-paging-2026-11-11.md)
- [docs/verification/ntfs-metadata-2026-11-11.md](docs/verification/ntfs-metadata-2026-11-11.md)
- [native/windows/README.md](native/windows/README.md)
- [native/windows/src/addon.cc](native/windows/src/addon.cc)
- [native/windows/src/authority.hpp](native/windows/src/authority.hpp)
- [native/windows/src/filesystem.cc](native/windows/src/filesystem.cc)
- [native/windows/src/process.cc](native/windows/src/process.cc)
- [scripts/build-windows-native.mjs](scripts/build-windows-native.mjs)
- [scripts/lib/real-ghidra-socket-boundary.mjs](scripts/lib/real-ghidra-socket-boundary.mjs)
- [scripts/verify-windows-native-artifact.mjs](scripts/verify-windows-native-artifact.mjs)
- [scripts/verify-windows-native-inspection.mjs](scripts/verify-windows-native-inspection.mjs)
- [scripts/verify-windows-native.mjs](scripts/verify-windows-native.mjs)
- [src/application/ntfs/NtfsJournalCache.ts](src/application/ntfs/NtfsJournalCache.ts)
- [src/application/ntfs/NtfsJournalPaging.test.ts](src/application/ntfs/NtfsJournalPaging.test.ts)
- [src/application/ntfs/NtfsJournalService.test.ts](src/application/ntfs/NtfsJournalService.test.ts)
- [src/application/ntfs/NtfsJournalService.ts](src/application/ntfs/NtfsJournalService.ts)
- [src/artifacts/NtfsMftArtifactReader.test.ts](src/artifacts/NtfsMftArtifactReader.test.ts)
- [src/artifacts/NtfsMftArtifactReader.ts](src/artifacts/NtfsMftArtifactReader.ts)
- [src/artifacts/artifactFormats.test.ts](src/artifacts/artifactFormats.test.ts)
- [src/artifacts/artifactFormats.ts](src/artifacts/artifactFormats.ts)
- [src/cli/ntfsJournalCommand.ts](src/cli/ntfsJournalCommand.ts)
- [src/contracts/ntfsJournalToolContracts.ts](src/contracts/ntfsJournalToolContracts.ts)
- [src/domain/artifactFormatMetadata.ts](src/domain/artifactFormatMetadata.ts)
- [src/domain/artifactOperationError.ts](src/domain/artifactOperationError.ts)
- [src/domain/windows/ntfsJournalCorrelation.test.ts](src/domain/windows/ntfsJournalCorrelation.test.ts)
- [src/domain/windows/ntfsJournalCorrelation.ts](src/domain/windows/ntfsJournalCorrelation.ts)
- [src/domain/windows/ntfsJournalQuery.ts](src/domain/windows/ntfsJournalQuery.ts)
- [src/domain/windows/ntfsJournalTimeline.test.ts](src/domain/windows/ntfsJournalTimeline.test.ts)
- [src/domain/windows/ntfsJournalTimeline.ts](src/domain/windows/ntfsJournalTimeline.ts)
- [src/domain/windows/ntfsMft.test.ts](src/domain/windows/ntfsMft.test.ts)
- [src/domain/windows/ntfsMft.ts](src/domain/windows/ntfsMft.ts)
- [src/domain/windows/ntfsMftAttributes.test.ts](src/domain/windows/ntfsMftAttributes.test.ts)
- [src/domain/windows/ntfsMftAttributes.ts](src/domain/windows/ntfsMftAttributes.ts)
- [src/domain/windows/ntfsMftExtensions.test.ts](src/domain/windows/ntfsMftExtensions.test.ts)
- [src/domain/windows/ntfsUsnJournal.test.ts](src/domain/windows/ntfsUsnJournal.test.ts)
- [src/domain/windows/ntfsUsnJournal.ts](src/domain/windows/ntfsUsnJournal.ts)
- [src/ghidra/GhidraTransport.ts](src/ghidra/GhidraTransport.ts)
- [src/javascript/analysis/JavaScriptAnalysisSourceTransfer.test.ts](src/javascript/analysis/JavaScriptAnalysisSourceTransfer.test.ts)
- [src/javascript/analysis/JavaScriptAnalysisSourceTransfer.ts](src/javascript/analysis/JavaScriptAnalysisSourceTransfer.ts)
- [src/windows/WindowsNativeLoader.test.ts](src/windows/WindowsNativeLoader.test.ts)
- [src/windows/WindowsNativeLoader.ts](src/windows/WindowsNativeLoader.ts)
- [src/windows/WindowsOwnedProcess.test.ts](src/windows/WindowsOwnedProcess.test.ts)
- [src/windows/WindowsOwnedProcess.ts](src/windows/WindowsOwnedProcess.ts)
- [src/windows/WindowsPrivateRuntime.test.ts](src/windows/WindowsPrivateRuntime.test.ts)
- [src/windows/WindowsPrivateRuntime.ts](src/windows/WindowsPrivateRuntime.ts)
- [tests/boundary/mcp/ntfsJournal.test.ts](tests/boundary/mcp/ntfsJournal.test.ts)
- [tests/boundary/mcp/ntfsMftAdmission.test.ts](tests/boundary/mcp/ntfsMftAdmission.test.ts)
- [tests/fixtures/ntfsMftExtension.ts](tests/fixtures/ntfsMftExtension.ts)
- [tests/fixtures/windows-native-inspection-failure.cc](tests/fixtures/windows-native-inspection-failure.cc)
- [tests/fixtures/windows/processBoundary.cc](tests/fixtures/windows/processBoundary.cc)

</details>



## Purpose and Scope

This page documents REA's offline NTFS metadata inspection subsystem, located in `src/domain/windows/`, `src/artifacts/`, and `src/application/ntfs/`. This module enables analysts to parse, correlate, and page through raw acquired NTFS artifacts (`$MFT` streams and USN change journals V2, V3, and V4) without mounting the underlying filesystem or requiring active Windows kernel drivers. It also covers the Windows-native helper architecture (`src/windows/` and `native/windows/`) used for owned-process execution and local file authority enforcement.

---

## 1. $MFT Record and Attribute Parsing

The `$MFT` parser decodes raw NTFS file record streams (`FILE` records). Each record starts with a 42+ byte header containing magic bytes (`FILE`), sequence numbers, flags, used/total byte counts, and an update sequence array (USA) used for sector fixup verification.

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["parseMftIndex"] --> B["hasMftFileRecordSignature"]
        B --> C["VerifyRecordFixups"]
        C --> D["readMftAttributes"]
        D --> E["MftAttributeListResolution"]
    end
```
*Figure 1: MFT Record Parsing Pipeline*

Sources: `[src/domain/windows/ntfsMft.ts:1-120](), [src/domain/windows/ntfsMftAttributes.ts:1-15]()`

### Record Headers and Fixups
NTFS divides records into 512-byte sectors (`FIXUP_SECTOR_BYTES`) [src/domain/windows/ntfsMft.ts:36-36](). The last two bytes of each sector store a trailer that is overwritten during writes with a multi-sector transfer value (the update sequence number). The parser extracts this array via `MftRecordFixups` [src/domain/windows/ntfsMft.ts:72-84]() to verify integrity before scanning attributes. Records exceeding declared bounds or failing fixup verification are flagged in `MftMetadata` [src/domain/windows/ntfsMft.ts:153-171]().

Sources: `[src/domain/windows/ntfsMft.ts:46-119]()`

---

## 2. USN Journal (V2, V3, V4) Decoding

The USN change journal decoder in `src/domain/windows/ntfsUsnJournal.ts` parses change records across three version specifications:
* **V2**: 60-byte base header with 8-byte file and parent references.
* **V3**: 80-byte header featuring 128-bit (16-byte) file and parent opaque identifiers.
* **V4**: Extent-oriented records tracking modifications across volume ranges (`extentSample`, remaining extents, and V4 chunk identifiers).

```mermaid
graph TD
    subgraph "Code Entity Space"
        F["parseUsnRecordStream"] --> G["parseUsnRecordV2"]
        F --> H["parseUsnRecordV3"]
        F --> I["parseUsnRecordV4"]
        G --> J["ntfsUsnJournalResultSchema"]
        H --> J
        I --> J
    end
```
*Figure 2: USN Journal Record Decoding Subsystem*

Sources: `[src/domain/windows/ntfsUsnJournal.ts:1-100]()`, `[src/domain/windows/ntfsJournalQuery.ts:87-136]()`

Sources: `[src/domain/windows/ntfsUsnJournal.ts:1-120](), [src/domain/windows/ntfsJournalQuery.ts:87-136]()`

---

## 3. MFT and USN Journal Correlation & Paging

To reconstruct timelines, journal entries must be correlated against `$MFT` record slots. The helper `createUsnMftCorrelator` [src/domain/windows/ntfsJournalCorrelation.ts:34-75]() builds an in-memory lookup map from verified base records, mapping 64-bit combined file references (`sequenceNumber << 48 | index`) to their corresponding MFT slots.

```mermaid
graph TD
    subgraph "Code Entity Space"
        K["createUsnMftCorrelator"] --> L["CorrelatableRecord"]
        L --> M["byReferenceMap"]
        M --> N["composeNtfsJournalTimeline"]
        N --> O["ntfsJournalResultSchema"]
    end
```
*Figure 3: MFT/Journal Correlation and Timeline Composition*

Sources: `[src/domain/windows/ntfsJournalCorrelation.ts:34-75](), [src/domain/windows/ntfsJournalTimeline.ts:1-50]()`

Sources: `[src/domain/windows/ntfsJournalCorrelation.ts:1-75](), [src/domain/windows/ntfsJournalTimeline.ts:1-60]()`

---

## 4. Service Caching and Execution (`NtfsJournalService`)

`NtfsJournalService` manages stable artifact reading, state validation, and caching via `NtfsJournalCache` [src/application/ntfs/NtfsJournalService.ts:1-120](). When an analyst queries an NTFS acquisition, the service enforces a 64 MiB working-set limit per file (`NTFS_JOURNAL_FILE_BYTES`) [src/domain/windows/ntfsJournalQuery.ts:17-17]() and maps low-level read failures (`ArtifactReaderFailure`) into domain-typed analysis errors (`AnalysisArtifactChangedError`, `AnalysisResourceConstraintError`) [src/application/ntfs/NtfsJournalService.ts:70-120]().

Sources: `[src/application/ntfs/NtfsJournalService.ts:1-163](), [src/application/ntfs/NtfsJournalCache.ts:1-50]()`

---

## 5. Tool, CLI, and MCP Contracts (`inspect_ntfs_journal`)

The forensic inspection capability is exposed uniformly across the CLI and the MCP protocol through the `inspect_ntfs_journal` tool.

### Input and Output Schemas
* **Input Schema (`ntfsJournalInputSchema`)**: Requires `mft_path`, `journal_path`, `start_file_offset`, `max_rows` (1–200, default 50), `mft_record_limit` (0–32), and `mft_record_start` [src/domain/windows/ntfsJournalQuery.ts:27-49]().
* **Output Schema (`ntfsJournalResultSchema`)**: Encapsulates source digests (`mft`, `journal`), `mftMetadata`, paginated timeline `rows` (events or coverage gaps), `historyCompleteness`, and `nextFileOffset` [src/domain/windows/ntfsJournalQuery.ts:87-136]().

Sources: `[src/domain/windows/ntfsJournalQuery.ts:1-136](), [src/contracts/ntfsJournalToolContracts.ts:1-30]()`

---

## 6. Windows Native Addon and Owned-Process Helpers

For live Windows host inspections, REA utilizes a native Node.js addon (`native/windows/`) and supporting TypeScript loaders (`src/windows/`) to handle process sandboxing, DACL validation, and job memory limits.

* **`WindowsNativeLoader`**: Locates and loads the compiled native authority module.
* **`WindowsPrivateRuntime`**: Enforces strict process isolation, isolating memory and file handles.
* **`WindowsOwnedProcess`**: Manages subprocess lifecycles with security attributes.
* **`native/windows/src/filesystem.cc`**: Implements Win32 file path canonicalization, volume validation (`GetVolumeInformationByHandleW` for NTFS/ReFS) [native/windows/src/filesystem.cc:64-83](), and handle auditing.

Sources: `[native/windows/src/filesystem.cc:1-104](), [src/windows/WindowsNativeLoader.ts:1-50](), [src/windows/WindowsPrivateRuntime.ts:1-50](), [src/windows/WindowsOwnedProcess.ts:1-50]()`

---

# Page: Artifacts and Packages

# Artifacts and Packages

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [scripts/lib/ghidra-reference-snapshot-e2e.mjs](scripts/lib/ghidra-reference-snapshot-e2e.mjs)
- [src/artifacts/ArtifactProvider.ts](src/artifacts/ArtifactProvider.ts)
- [src/cli/artifactCommands.ts](src/cli/artifactCommands.ts)
- [src/contracts/artifactToolContracts.ts](src/contracts/artifactToolContracts.ts)
- [src/contracts/managed/managedToolContracts.ts](src/contracts/managed/managedToolContracts.ts)
- [src/contracts/native/nativeToolContracts.ts](src/contracts/native/nativeToolContracts.ts)
- [src/contracts/sessionLifecycleInputs.ts](src/contracts/sessionLifecycleInputs.ts)
- [src/contracts/sessionPathInputs.test.ts](src/contracts/sessionPathInputs.test.ts)
- [src/contracts/sessionStatusContract.ts](src/contracts/sessionStatusContract.ts)
- [src/domain/analysisView/artifactInventoryView.ts](src/domain/analysisView/artifactInventoryView.ts)
- [src/domain/analysisView/managedArtifactView.ts](src/domain/analysisView/managedArtifactView.ts)
- [src/domain/artifactInspection.ts](src/domain/artifactInspection.ts)
- [src/server/registerArtifactTools.ts](src/server/registerArtifactTools.ts)
- [src/server/registerEvidenceTools.ts](src/server/registerEvidenceTools.ts)
- [src/server/registerManagedTools.ts](src/server/registerManagedTools.ts)
- [src/server/registerNativeTools.ts](src/server/registerNativeTools.ts)
- [tests/boundary/filesystem/dosComTarget.test.ts](tests/boundary/filesystem/dosComTarget.test.ts)
- [tests/boundary/mcp/managedArtifactSummaryMcp.test.ts](tests/boundary/mcp/managedArtifactSummaryMcp.test.ts)
- [tests/boundary/providers/native/artifactProvider.archiveInventory.test.ts](tests/boundary/providers/native/artifactProvider.archiveInventory.test.ts)
- [tests/boundary/providers/native/artifactProvider.directoryInventory.test.ts](tests/boundary/providers/native/artifactProvider.directoryInventory.test.ts)
- [tests/boundary/providers/native/artifactProvider.extraction.test.ts](tests/boundary/providers/native/artifactProvider.extraction.test.ts)
- [tests/boundary/providers/native/artifactProvider.extractionFormat.test.ts](tests/boundary/providers/native/artifactProvider.extractionFormat.test.ts)
- [tests/boundary/providers/native/artifactProvider.extractionIdentity.test.ts](tests/boundary/providers/native/artifactProvider.extractionIdentity.test.ts)

</details>



REA provides a comprehensive subsystem for inspecting, inventorying, hashing, and extracting contents from complex package formats, archives, file systems, and single-executable binaries [src/artifacts/extraction/ArtifactExtraction.ts:81-85](). This architecture includes specialized readers for zip, asar, dmg, directories, and platform containers [src/artifacts/ArtifactReader.ts:43-69](), content-addressed artifact graphs [src/domain/artifactGraph.ts:156-160](), deterministically ordered inventories [src/artifacts/inventory/ArtifactGraphConstruction.ts:76-88](), robust artifact comparison engines [src/domain/artifactComparison.ts:117-120](), and secure extraction pipelines [src/artifacts/extraction/ArtifactExtraction.ts:81-85]().

This page offers a high-level architectural overview of REA's artifact handling capabilities. As a parent page, it introduces the major subsystems and links to dedicated child pages for detailed technical specifications.

Sources:
- [src/artifacts/ArtifactReader.ts:43-69]()
- [src/artifacts/extraction/ArtifactExtraction.ts:81-85]()
- [src/artifacts/inventory/ArtifactGraphConstruction.ts:76-88]()
- [src/domain/artifactComparison.ts:117-120]()
- [src/domain/artifactGraph.ts:156-160]()

---

## Artifact Readers

REA implements a collection of format-specific readers via the `ArtifactReader` abstraction layer [src/artifacts/ArtifactReader.ts:43-69](). These readers handle format-specific parsing and extraction mechanics while exposing a unified asynchronous iterator interface for traversing entries:

*   **Zip archives**: Handled by `ZipArtifactReader`.
*   **ASAR archives**: Handled by `AsarArtifactReader`, supporting direct entry streaming and header parsing [src/artifacts/inventory/scanCanonical.ts:141-142]().
*   **DMG disk images**: Handled by `NativeDmgArtifactReader` with read-only mounting capabilities [src/artifacts/inventory/scanCanonical.ts:184-187]().
*   **Directories**: Handled by `DirectoryArtifactReader` treating ordinary file system trees as canonical containers [src/artifacts/inventory/classify.ts:112-118]().
*   **Mach-O slices**: Handled by `MachOSliceArtifactReader` for universal binary slices [src/domain/binaryTarget.ts:76-82]().
*   **Specialized formats**: PyInstaller, Godot PCK, and Node.js SEA blobs [src/artifacts/inventory/classify.ts:32-33]().

These readers incorporate cancellation signals (`AbortSignal`), backpressure management, and lifecycle hooks to handle resource ownership safely through `ArtifactResourceScope` [src/artifacts/extraction/ArtifactExtraction.ts:81-85]().

Title: Artifact Readers Bridge from Concepts to Code Classes
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Zip Package Reader"] --> B["ASAR Archive Streamer"]
        B --> C["DMG Image Mount Reader"]
        C --> D["Node SEA Blob Reader"]
    end
    subgraph "Code Entity Space"
        E["ZipArtifactReader"] --> F["AsarArtifactReader"]
        F --> G["NativeDmgArtifactReader"]
        G --> H["NodeSeaArtifactReader"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources:
- [src/artifacts/ArtifactReader.ts:43-69]()
- [src/artifacts/NodeSeaArtifactReader.ts:44-46]()
- [src/artifacts/extraction/ArtifactExtraction.ts:81-85]()
- [src/artifacts/inventory/classify.ts:32-33]()
- [src/artifacts/inventory/scanCanonical.ts:141-142]()
- [src/domain/binaryTarget.ts:76-82]()

For details, see [Artifact Readers](#5.1).

---

## Artifact Inventory and Extraction

The artifact inventory subsystem orchestrates read-only inventory scanning and exclusive extraction workflows [src/artifacts/extraction/ArtifactExtraction.ts:81-85](). The inventory scan classifies roots, traverses structural boundaries, and builds a content-addressed graph composed of `ArtifactNode` and `ArtifactOccurrence` records [src/domain/artifactGraph.ts:156-190](). 

Key aspects of this subsystem include:
*   **Authorized Inventory**: Validates input boundaries and prevents path traversal [src/artifacts/inventory/scanCanonical.ts:63-68]().
*   **Deterministic Ordering**: Enforces stable sorting of entries to guarantee reproducible manifests [src/domain/artifactComparison.ts:76-92]().
*   **Extraction Pipeline**: `extractArtifact` materializes regular files into isolated temporary directories under strict integrity verification and policies defined in `ArtifactExtractionInput` [src/artifacts/extraction/ArtifactExtraction.ts:65-85]().

Title: Inventory and Extraction Architecture Bridge
```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Artifact Extraction Input"] --> B["Extraction Execution"]
        B --> C["Canonical Inventory Scan"]
        C --> D["Materialized File Tree"]
    end
    subgraph "Code Entity Space"
        E["ArtifactExtractionInput"] --> F["extractArtifact"]
        F --> G["scanCanonicalArtifactInventoryInScope"]
        G --> H["materializeArtifactInventoryInScope"]
    end
    A -.-> E
    B -.-> F
    C -.-> G
    D -.-> H
```

Sources:
- [src/artifacts/extraction/ArtifactExtraction.ts:65-85]()
- [src/artifacts/inventory/scanCanonical.ts:63-68]()
- [src/domain/artifactComparison.ts:76-92]()
- [src/domain/artifactGraph.ts:156-190]()

For details, see [Artifact Inventory and Extraction](#5.2).

---

## Binary Target Resolution

When artifacts contain executable binaries, REA performs target resolution to identify entry points, parse format headers, and compute digests. This involves:

*   **Target Parsing**: Identifying executable targets via `parseBinaryTarget` across container boundaries [src/application/BinaryTargetResolver.ts:169-174]().
*   **App Bundle Resolution**: Locating application bundles (such as macOS `.app` directories or iOS `.ipa` containers) and resolving layout metadata [src/application/AppBundleExecutable.ts:105-140]().
*   **Slice Selection**: Extracting specific architecture slices from universal (FAT) Mach-O files [src/domain/binaryTarget.ts:76-82]().
*   **Header Parsing**: Inspecting ELF, PE, and Mach-O headers for load commands, symbols, and dependencies [src/domain/binaryTarget.ts:116-141]().
*   **Digest Calculation**: Applying SHA-256 hashing to reliably fingerprint target components.

Sources:
- [src/application/AppBundleExecutable.ts:105-140]()
- [src/application/BinaryTargetResolver.ts:169-174]()
- [src/domain/binaryTarget.ts:76-141]()

For details, see [Binary Target Resolution](#5.3).

---

# Page: Artifact Readers

# Artifact Readers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/desktop-applications.md](docs/desktop-applications.md)
- [docs/error-contract.schema.json](docs/error-contract.schema.json)
- [src/artifacts/ArtifactHash.ts](src/artifacts/ArtifactHash.ts)
- [src/artifacts/ArtifactOperationFailure.ts](src/artifacts/ArtifactOperationFailure.ts)
- [src/artifacts/AsarArtifactReader.ts](src/artifacts/AsarArtifactReader.ts)
- [src/artifacts/AsarEntryStream.ts](src/artifacts/AsarEntryStream.ts)
- [src/artifacts/AsarFailure.ts](src/artifacts/AsarFailure.ts)
- [src/artifacts/AsarListing.ts](src/artifacts/AsarListing.ts)
- [src/artifacts/AsarNode.ts](src/artifacts/AsarNode.ts)
- [src/artifacts/DesktopApplicationReader.ts](src/artifacts/DesktopApplicationReader.ts)
- [src/artifacts/DesktopFileInspection.ts](src/artifacts/DesktopFileInspection.ts)
- [src/artifacts/DirectoryArtifactReader.ts](src/artifacts/DirectoryArtifactReader.ts)
- [src/artifacts/MachOSliceArtifactReader.test.ts](src/artifacts/MachOSliceArtifactReader.test.ts)
- [src/artifacts/MachOSliceArtifactReader.ts](src/artifacts/MachOSliceArtifactReader.ts)
- [src/artifacts/NativeDmgArtifactReader.ts](src/artifacts/NativeDmgArtifactReader.ts)
- [src/artifacts/NativeDmgOwnership.ts](src/artifacts/NativeDmgOwnership.ts)
- [src/artifacts/NativeDmgProtocol.test.ts](src/artifacts/NativeDmgProtocol.test.ts)
- [src/artifacts/NativeDmgRootObservation.test.ts](src/artifacts/NativeDmgRootObservation.test.ts)
- [src/artifacts/UnityFsArtifactReader.test.ts](src/artifacts/UnityFsArtifactReader.test.ts)
- [src/artifacts/WxapkgArtifactReader.test.ts](src/artifacts/WxapkgArtifactReader.test.ts)
- [src/artifacts/ZipArtifactReader.test.ts](src/artifacts/ZipArtifactReader.test.ts)
- [src/artifacts/ZipArtifactReader.ts](src/artifacts/ZipArtifactReader.ts)
- [src/artifacts/apple/InterfaceBuilderDecodeBudget.test.ts](src/artifacts/apple/InterfaceBuilderDecodeBudget.test.ts)
- [src/artifacts/deno/DenoVirtualFs.test.ts](src/artifacts/deno/DenoVirtualFs.test.ts)
- [src/artifacts/javascript/JavaScriptArtifactFiles.ts](src/artifacts/javascript/JavaScriptArtifactFiles.ts)
- [src/browser/ElectronFileScope.cleanup.test.ts](src/browser/ElectronFileScope.cleanup.test.ts)
- [src/browser/ElectronFileScope.nodes.test.ts](src/browser/ElectronFileScope.nodes.test.ts)
- [src/browser/ElectronFileScope.ts](src/browser/ElectronFileScope.ts)
- [src/cli/desktopApplicationCommands.ts](src/cli/desktopApplicationCommands.ts)
- [src/contracts/errorSchemas.ts](src/contracts/errorSchemas.ts)
- [src/domain/desktopApplication.ts](src/domain/desktopApplication.ts)
- [src/domain/desktopApplicationProjection.test.ts](src/domain/desktopApplicationProjection.test.ts)
- [src/domain/desktopApplicationProjection.ts](src/domain/desktopApplicationProjection.ts)
- [src/domain/godotPckFormat.ts](src/domain/godotPckFormat.ts)
- [src/domain/managed/managedApplicationGraph.ts](src/domain/managed/managedApplicationGraph.ts)
- [src/domain/managed/managedApplicationGraphCoverage.ts](src/domain/managed/managedApplicationGraphCoverage.ts)
- [src/domain/managed/managedApplicationGraphNodes.ts](src/domain/managed/managedApplicationGraphNodes.ts)
- [src/domain/managed/managedApplicationGraphRelations.ts](src/domain/managed/managedApplicationGraphRelations.ts)
- [src/domain/managed/managedInspectionEvidence.ts](src/domain/managed/managedInspectionEvidence.ts)
- [src/domain/sourceMapContents.test.ts](src/domain/sourceMapContents.test.ts)
- [src/domain/sourceMapContents.ts](src/domain/sourceMapContents.ts)
- [src/native/parsers/lipo.test.ts](src/native/parsers/lipo.test.ts)
- [src/native/parsers/lipo.ts](src/native/parsers/lipo.ts)
- [tests/acceptance/applications/javascriptAsarCollisionCli.test.ts](tests/acceptance/applications/javascriptAsarCollisionCli.test.ts)
- [tests/acceptance/artifactDmgAttachmentRecoveryCli.test.ts](tests/acceptance/artifactDmgAttachmentRecoveryCli.test.ts)
- [tests/acceptance/artifactZipCurrentDirectory.test.ts](tests/acceptance/artifactZipCurrentDirectory.test.ts)
- [tests/boundary/cli/artifactZstandardWindow.test.ts](tests/boundary/cli/artifactZstandardWindow.test.ts)
- [tests/boundary/cli/desktopApplicationCli.test.ts](tests/boundary/cli/desktopApplicationCli.test.ts)
- [tests/boundary/filesystem/artifactZipIntegrity.test.ts](tests/boundary/filesystem/artifactZipIntegrity.test.ts)
- [tests/boundary/filesystem/artifactZipRelativePaths.test.ts](tests/boundary/filesystem/artifactZipRelativePaths.test.ts)
- [tests/boundary/filesystem/asarInventoryFreshness.test.ts](tests/boundary/filesystem/asarInventoryFreshness.test.ts)
- [tests/boundary/filesystem/asarListingAdmission.test.ts](tests/boundary/filesystem/asarListingAdmission.test.ts)
- [tests/boundary/filesystem/asarReaderCleanup.test.ts](tests/boundary/filesystem/asarReaderCleanup.test.ts)
- [tests/boundary/filesystem/asarStreamingAllocation.test.ts](tests/boundary/filesystem/asarStreamingAllocation.test.ts)
- [tests/boundary/filesystem/denoStandaloneIntegration.test.ts](tests/boundary/filesystem/denoStandaloneIntegration.test.ts)
- [tests/boundary/filesystem/desktopApplication.test.ts](tests/boundary/filesystem/desktopApplication.test.ts)
- [tests/boundary/filesystem/electronFileScope.test.ts](tests/boundary/filesystem/electronFileScope.test.ts)
- [tests/boundary/filesystem/javascriptArtifactContentIdentity.test.ts](tests/boundary/filesystem/javascriptArtifactContentIdentity.test.ts)
- [tests/boundary/filesystem/javascriptArtifactReconstruction.test.ts](tests/boundary/filesystem/javascriptArtifactReconstruction.test.ts)
- [tests/boundary/filesystem/javascriptIntegrityPolicy.test.ts](tests/boundary/filesystem/javascriptIntegrityPolicy.test.ts)
- [tests/boundary/filesystem/javascriptNestedReaderCleanup.test.ts](tests/boundary/filesystem/javascriptNestedReaderCleanup.test.ts)
- [tests/boundary/filesystem/keyedArchiveDateRange.test.ts](tests/boundary/filesystem/keyedArchiveDateRange.test.ts)
- [tests/boundary/filesystem/keyedArchiveIntegerAmbiguity.test.ts](tests/boundary/filesystem/keyedArchiveIntegerAmbiguity.test.ts)
- [tests/boundary/filesystem/keyedArchiveScalarIdentity.test.ts](tests/boundary/filesystem/keyedArchiveScalarIdentity.test.ts)
- [tests/boundary/filesystem/safeOutputTreeCloseFailures.test.ts](tests/boundary/filesystem/safeOutputTreeCloseFailures.test.ts)
- [tests/boundary/mcp/asarListingAdmissionMcp.test.ts](tests/boundary/mcp/asarListingAdmissionMcp.test.ts)
- [tests/boundary/providers/native/artifactProvider.machOSlices.test.ts](tests/boundary/providers/native/artifactProvider.machOSlices.test.ts)
- [tests/boundary/providers/native/artifactProvider.sourceCancellation.test.ts](tests/boundary/providers/native/artifactProvider.sourceCancellation.test.ts)
- [tests/boundary/providers/native/artifactProvider.zipCancellation.test.ts](tests/boundary/providers/native/artifactProvider.zipCancellation.test.ts)
- [tests/boundary/providers/native/keyedArchiveEncoding.test.ts](tests/boundary/providers/native/keyedArchiveEncoding.test.ts)
- [tests/boundary/providers/native/machoSliceReader.test.ts](tests/boundary/providers/native/machoSliceReader.test.ts)
- [tests/boundary/providers/native/nativeDmgArtifactReader.test.ts](tests/boundary/providers/native/nativeDmgArtifactReader.test.ts)
- [tests/composition/analysis-sessions/binarySessionCleanupRetry.test.ts](tests/composition/analysis-sessions/binarySessionCleanupRetry.test.ts)
- [tests/composition/analysis-sessions/managedApplicationGraph.test.ts](tests/composition/analysis-sessions/managedApplicationGraph.test.ts)
- [tests/composition/analysis-sessions/providerBinding.test.ts](tests/composition/analysis-sessions/providerBinding.test.ts)
- [tests/conformance/contracts/analysisErrorProjection.test.ts](tests/conformance/contracts/analysisErrorProjection.test.ts)
- [tests/fixtures/asarHeader.ts](tests/fixtures/asarHeader.ts)
- [tests/fixtures/javascriptPrimitiveExpansion.ts](tests/fixtures/javascriptPrimitiveExpansion.ts)
- [tests/fixtures/keyedArchiveNumberMetadata.ts](tests/fixtures/keyedArchiveNumberMetadata.ts)
- [tests/fixtures/native-macos/archive-xml-encoding/README.md](tests/fixtures/native-macos/archive-xml-encoding/README.md)
- [tests/fixtures/native-macos/archive-xml-encoding/archive.xml](tests/fixtures/native-macos/archive-xml-encoding/archive.xml)
- [tests/fixtures/native-macos/archive-xml-encoding/producer.swift](tests/fixtures/native-macos/archive-xml-encoding/producer.swift)
- [tests/fixtures/zipZstandard.ts](tests/fixtures/zipZstandard.ts)
- [tests/process-global/asarSnapshotOperation.test.ts](tests/process-global/asarSnapshotOperation.test.ts)
- [tests/process-global/dmgCancellationReason.test.ts](tests/process-global/dmgCancellationReason.test.ts)
- [tests/process-global/javascriptArtifactVerification.test.ts](tests/process-global/javascriptArtifactVerification.test.ts)
- [tests/support/javascriptApplicationScope.ts](tests/support/javascriptApplicationScope.ts)

</details>



## Purpose and Scope

This page details the implementation of artifact readers within REA, which abstract the complexities of archive, container, and filesystem formats. These readers conform to the `ArtifactReader` interface [src/artifacts/ArtifactReader.ts:38](), providing a unified abstraction for iterating over entries and streaming their contents. The focus spans `ZipArtifactReader`, `AsarArtifactReader`, `NativeDmgArtifactReader`, `DirectoryArtifactReader`, `MachOSliceArtifactReader`, specialized executable containers (PyInstaller, Godot PCK, and Node SEA), and their mechanisms for backpressure, cancellation, and FIFO race handling.

Sources:
* [src/artifacts/ArtifactReader.ts:38]()

## ArtifactReader Interface

The core contract for reading artifacts is defined by the `ArtifactReader` interface [src/artifacts/ArtifactReader.ts:38](). Implementations provide asynchronous entry traversal, streaming content access, resource cleanup, and command provenance tracking.

```typescript
interface ArtifactReader {
  readonly format: ArtifactFormat;
  entries(signal?: AbortSignal, options?: ArtifactTraversalOptions): AsyncIterable<ArtifactEntry>;
  open(entry: ArtifactEntry, signal?: AbortSignal): Promise<Readable>;
  close(): Promise<void>;
  provenance(): readonly ArtifactCommand[];
}
```

The `ArtifactEntry` schema represents individual nodes (files, directories, or symlinks) with metadata including declared and compressed sizes, executability, integrity digests, and format-specific attributes.

Sources:
* [src/artifacts/ArtifactReader.ts:38]()

## ZipArtifactReader and NodeFileReader

The `ZipArtifactReader` [src/artifacts/ZipArtifactReader.ts:171-182]() handles ZIP and Zip64 archives using `@zip.js/zip.js`. File I/O is managed by a private `NodeFileReader` class [src/artifacts/ZipArtifactReader.ts:101-168]() extending `@zip.js/zip.js`'s base `Reader` to consume Node.js `FileHandle` instances [src/artifacts/ZipArtifactReader.ts:2-46]().

### Implementation Mechanics

*   **Lazy Initialization**: `NodeFileReader.init()` [src/artifacts/ZipArtifactReader.ts:115-118]() opens regular files with symlink rejection policies and validates stable file state [src/artifacts/ZipArtifactReader.ts:120-124]().
*   **Positional Reads**: `NodeFileReader.readUint8Array()` [src/artifacts/ZipArtifactReader.ts:130-161]() performs bounds checks, enforces metadata read budgets (`maximumReadBytes`) [src/artifacts/ZipArtifactReader.ts:146-152](), and loops over `handle.read()` to prevent short read truncation via `readFileHandleRange` [src/artifacts/ZipArtifactReader.ts:46]().
*   **Integrity and Overlaps**: `ZipArtifactReader` configures `ZipReader` with `checkSignature: true`, `checkOverlappingEntry: true`, and tolerant filename decoding [src/artifacts/ZipArtifactReader.ts:90-99]() while applying its own canonical path validation [tests/boundary/filesystem/artifactZipIntegrity.test.ts:91-143]().
*   **Custom Codecs**: Method 93 (Zstandard) decompression is registered globally via `registerCodec` [src/artifacts/ZipArtifactReader.ts:83-87]() and implemented through `ZipZstandardDecompressionStream` [src/artifacts/ZipArtifactReader.ts:62-79](), enforcing a maximum window log cap (`ZIP_ZSTANDARD_WINDOW_LOG_MAX`) [src/artifacts/ZipArtifactReader.ts:54-59]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        NFR["NodeFileReader.init"] --> OR["openRegularFile"];
        OR --> RUA["NodeFileReader.readUint8Array"];
        RUA --> RFHR["readFileHandleRange"];
        RFHR --> ZGG["ZipReader.getEntriesGenerator"];
        ZGG --> ZAR["ZipArtifactReader.entries"];
    end

    subgraph "Natural Language Space"
        A["Archive Discovery"] --> B["FileHandle Initialization"];
        B --> C["Positional Metadata Read"];
        C --> D["Zip.js Stream Parsing"];
        D --> E["Yield ArtifactEntry Stream"];
    end

    NFR -.-> B;
    RUA -.-> C;
    ZGG -.-> D;
    ZAR -.-> E;

    subgraph "Cancellation & Budgets"
        AS["AbortSignal"] --> AAR["assertArtifactReadActive"];
        MRB["maximumReadBytes"] --> ARF["ArtifactReaderFailure limit"];
    end
```
**Diagram: ZipArtifactReader Pipeline Bridge (`NodeFileReader`, `ZipReader`, `ZipArtifactReader`)**

Sources:
* [src/artifacts/ZipArtifactReader.ts:2-168]()
* [src/artifacts/ZipArtifactReader.ts:171-182]()
* [tests/boundary/filesystem/artifactZipIntegrity.test.ts:91-143]()

## AsarArtifactReader and Entry Streaming

The `AsarArtifactReader` [src/artifacts/AsarArtifactReader.ts:51-64]() parses Electron ASAR archives, managing raw header extraction [src/artifacts/AsarArtifactReader.ts:135-176](), unpacked companion files [src/artifacts/AsarArtifactReader.ts:117](), and range-streamed member reads [src/artifacts/AsarArtifactReader.ts:178-198]().

### Implementation Mechanics

*   **Header Admission and Freshness**: `prepareContainer()` and `#admitHeader()` [src/artifacts/AsarArtifactReader.ts:135-176]() bypass header caching, enforcing ASAR header admission rules [src/config/asarHeaderAdmission.js]() before listing entries via `readAsarListing()` [src/artifacts/AsarListing.ts]().
*   **Stream Validation**: `readValidatedAsarEntry()` [src/artifacts/AsarEntryStream.ts]() wraps raw file handles and unpacked paths, projecting stream errors and validating byte bounds.

```mermaid
graph TD
    subgraph "Code Entity Space"
        AAR["AsarArtifactReader.entries"] --> PC["prepareContainer"];
        PC --> AH["AsarArtifactReader.#admitHeader"];
        AH --> RAL["readAsarListing"];
        RAL --> YE["Yield ArtifactEntry"];

        OPE["AsarArtifactReader.open"] --> VS["Validate entry state"];
        VS -- "Unpacked" --> OUS["openUnpackedStream"];
        VS -- "Packed" --> CRS["createReadStream"];
        OUS --> RVAE["readValidatedAsarEntry"];
        CRS --> RVAE;
        RVAE --> RS["Readable Stream"];
    end
```
**Diagram: AsarArtifactReader Execution (`AsarArtifactReader`, `readAsarListing`, `readValidatedAsarEntry`)**

Sources:
* [src/artifacts/AsarArtifactReader.ts:51-64]()
* [src/artifacts/AsarArtifactReader.ts:113]()
* [src/artifacts/AsarArtifactReader.ts:135-176]()
* [src/artifacts/AsarArtifactReader.ts:178-198]()
* [src/artifacts/AsarEntryStream.ts]()

## NativeDmgArtifactReader

The `NativeDmgArtifactReader` [src/artifacts/NativeDmgArtifactReader.ts:157-177]() provides macOS disk image traversal by wrapping `hdiutil` [src/artifacts/NativeDmgArtifactReader.ts:111-154]().

### Implementation Mechanics

*   **Platform Restriction**: Instantiation uses `execFileOutput` to invoke `/usr/bin/hdiutil` [src/artifacts/NativeDmgArtifactReader.ts:117-126]().
*   **Mount and Detach Lifecycle**: Attaches the image using `hdiutil attach` with temporary mount roots, parses plist output [src/artifacts/NativeDmgOwnership.ts](), and instantiates a nested `DirectoryArtifactReader` [src/artifacts/DirectoryArtifactReader.ts:90-103](). Detachment is handled in reverse order with retry backoff for busy APFS volumes [src/artifacts/NativeDmgArtifactReader.ts:42]().

Sources:
* [src/artifacts/NativeDmgArtifactReader.ts:42]()
* [src/artifacts/NativeDmgArtifactReader.ts:111-154]()
* [src/artifacts/NativeDmgArtifactReader.ts:157-177]()
* [src/artifacts/NativeDmgOwnership.ts]()

## DirectoryArtifactReader and FIFO Race Handling

The `DirectoryArtifactReader` reads uncompressed filesystems deterministically.

### Implementation Mechanics

*   **Deterministic Sorting**: Recursively traverses directories, sorting entries alphabetically after canonicalizing the root via `resolveArtifactSourcePath` [src/artifacts/DirectoryArtifactReader.ts:37]().
*   **FIFO Race Handling**: Records filesystem device and inode numbers (`sourceIdentity`) during discovery. When `open()` is called, it re-stats the file descriptor (`O_NOFOLLOW`) and compares device/inode values against the snapshot, throwing an `integrity` failure if modified or replaced [src/artifacts/DirectoryArtifactReader.ts:1-35]().

Sources:
* [src/artifacts/DirectoryArtifactReader.ts:1-37]()
* [src/artifacts/DirectoryArtifactReader.ts:106-180]()

## MachOSliceArtifactReader

The `MachOSliceArtifactReader` [src/artifacts/MachOSliceArtifactReader.ts:35-58]() parses universal Mach-O binaries.

### Implementation Mechanics

*   **Slice Discovery**: Runs `lipo -detailed_info` via the configured command runner [src/artifacts/MachOSliceArtifactReader.ts:79-83]().
*   **Structural Validation**: Verifies FAT headers and load commands against `lipo` slice records, yielding slice entries with precise byte ranges [src/artifacts/MachOSliceArtifactReader.ts:131-154]().

Sources:
* [src/artifacts/MachOSliceArtifactReader.ts:35-58]()
* [src/artifacts/MachOSliceArtifactReader.ts:79-83]()
* [src/artifacts/MachOSliceArtifactReader.ts:131-154]()

## Specialized Executable Container Readers (PyInstaller, Godot, NodeSEA)

REA includes specialized readers for packaged standalone executables:
*   **PyInstaller CArchive**: Parses archive metadata, table of contents (TOC layouts 2.0/2.1), and compressed/uncompressed payloads (such as `PYZ` archives and `.pyc` modules) without launching the binary.
*   **Godot PCK**: Inspects Godot engine PCK package files (`hasGodotPckHeader`, `readGodotPckHeaderFacts`), validating header magic, pack flags, file offsets, and embedded resource directories [src/artifacts/DesktopFileInspection.ts:4-6]().
*   **Node SEA (Single Executable Applications)**: Parses injected resource fusion blocks appended to Node.js native executables.

Sources:
* [src/artifacts/DesktopFileInspection.ts:4-6]()

## Backpressure, Cancellation, and Integrity Flows

All artifact readers integrate with Node.js streams and `AbortSignal`:
*   **Cancellation**: Checked via `assertArtifactReadActive(signal)` or `abortIfNeeded()` [src/artifacts/ZipArtifactReader.ts:1](). Aborted operations throw `ArtifactReaderFailure` with reason `cancelled`.
*   **Backpressure**: Handled via Node.js stream pipelines (`pipeline`) and drain listeners on `PassThrough` streams.

Sources:
* [src/artifacts/ZipArtifactReader.ts:1]()
* [src/artifacts/ArtifactReader.ts:38]()

---

# Page: Artifact Inventory and Extraction

# Artifact Inventory and Extraction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/InventoryProjectionEvidence.ts](src/application/InventoryProjectionEvidence.ts)
- [src/application/WebScriptExportService.ts](src/application/WebScriptExportService.ts)
- [src/application/android/AndroidApplicationService.ts](src/application/android/AndroidApplicationService.ts)
- [src/application/apple/AppleApplicationService.ts](src/application/apple/AppleApplicationService.ts)
- [src/application/artifacts/ArtifactCallerPaths.test.ts](src/application/artifacts/ArtifactCallerPaths.test.ts)
- [src/application/binary/BinarySessionExecution.ts](src/application/binary/BinarySessionExecution.ts)
- [src/application/harmony/HarmonyApplicationService.ts](src/application/harmony/HarmonyApplicationService.ts)
- [src/artifacts/ArtifactEmbeddedFormatProbes.test.ts](src/artifacts/ArtifactEmbeddedFormatProbes.test.ts)
- [src/artifacts/ArtifactPaths.test.ts](src/artifacts/ArtifactPaths.test.ts)
- [src/artifacts/ArtifactPaths.ts](src/artifacts/ArtifactPaths.ts)
- [src/artifacts/ArtifactReader.ts](src/artifacts/ArtifactReader.ts)
- [src/artifacts/SafeOutputTree.ts](src/artifacts/SafeOutputTree.ts)
- [src/artifacts/SafeOutputTreeCleanup.ts](src/artifacts/SafeOutputTreeCleanup.ts)
- [src/artifacts/SafeOutputTreeCreationFailure.ts](src/artifacts/SafeOutputTreeCreationFailure.ts)
- [src/artifacts/SafeOutputTreeIdentity.ts](src/artifacts/SafeOutputTreeIdentity.ts)
- [src/artifacts/SafeOutputTreeReadback.ts](src/artifacts/SafeOutputTreeReadback.ts)
- [src/artifacts/createArtifactReader.ts](src/artifacts/createArtifactReader.ts)
- [src/artifacts/extraction/ArtifactExtraction.ts](src/artifacts/extraction/ArtifactExtraction.ts)
- [src/artifacts/inventory/ArtifactGraphConstruction.test.ts](src/artifacts/inventory/ArtifactGraphConstruction.test.ts)
- [src/artifacts/inventory/ArtifactGraphConstruction.ts](src/artifacts/inventory/ArtifactGraphConstruction.ts)
- [src/artifacts/inventory/ArtifactInventory.ts](src/artifacts/inventory/ArtifactInventory.ts)
- [src/artifacts/inventory/ArtifactOccurrenceIdentity.test.ts](src/artifacts/inventory/ArtifactOccurrenceIdentity.test.ts)
- [src/artifacts/inventory/classify.ts](src/artifacts/inventory/classify.ts)
- [src/artifacts/inventory/reader.ts](src/artifacts/inventory/reader.ts)
- [src/artifacts/inventory/scanCanonical.ts](src/artifacts/inventory/scanCanonical.ts)
- [src/artifacts/inventory/scanReader.ts](src/artifacts/inventory/scanReader.ts)
- [src/artifacts/inventory/types.ts](src/artifacts/inventory/types.ts)
- [src/browser/assets/PublishWebScripts.ts](src/browser/assets/PublishWebScripts.ts)
- [src/cli/webScriptCommands.ts](src/cli/webScriptCommands.ts)
- [src/domain/android/androidApplication.ts](src/domain/android/androidApplication.ts)
- [src/domain/apple/appleApplication.test.ts](src/domain/apple/appleApplication.test.ts)
- [src/domain/apple/appleApplication.ts](src/domain/apple/appleApplication.ts)
- [src/domain/apple/appleBundleAnatomy.ts](src/domain/apple/appleBundleAnatomy.ts)
- [src/domain/artifactComparison.test.ts](src/domain/artifactComparison.test.ts)
- [src/domain/artifactComparison.ts](src/domain/artifactComparison.ts)
- [src/domain/artifactGraph.ts](src/domain/artifactGraph.ts)
- [src/domain/artifactPartialObservation.ts](src/domain/artifactPartialObservation.ts)
- [src/domain/harmony/harmonyApplication.ts](src/domain/harmony/harmonyApplication.ts)
- [src/domain/javascript/javascriptRuntimeReconciliationSchemas.ts](src/domain/javascript/javascriptRuntimeReconciliationSchemas.ts)
- [src/domain/mobileApplicationGraphProjection.ts](src/domain/mobileApplicationGraphProjection.ts)
- [src/domain/nativeConvention.ts](src/domain/nativeConvention.ts)
- [src/domain/urlComponents.test.ts](src/domain/urlComponents.test.ts)
- [src/domain/urlComponents.ts](src/domain/urlComponents.ts)
- [src/domain/webScriptExportError.ts](src/domain/webScriptExportError.ts)
- [src/domain/webScriptExportPlan.test.ts](src/domain/webScriptExportPlan.test.ts)
- [src/domain/webScriptExportPlan.ts](src/domain/webScriptExportPlan.ts)
- [src/server/registerWebScriptTool.ts](src/server/registerWebScriptTool.ts)
- [tests/acceptance/applications/appleLaunchdPlists.test.ts](tests/acceptance/applications/appleLaunchdPlists.test.ts)
- [tests/acceptance/applications/mobileDirectoryComponents.test.ts](tests/acceptance/applications/mobileDirectoryComponents.test.ts)
- [tests/acceptance/applications/webScriptPortablePathsCli.test.ts](tests/acceptance/applications/webScriptPortablePathsCli.test.ts)
- [tests/acceptance/artifactComparisonGodotPck.test.ts](tests/acceptance/artifactComparisonGodotPck.test.ts)
- [tests/acceptance/artifactExtractionCoverage.test.ts](tests/acceptance/artifactExtractionCoverage.test.ts)
- [tests/acceptance/harmonyArtifactJourney.test.ts](tests/acceptance/harmonyArtifactJourney.test.ts)
- [tests/boundary/cli/appleBundleDirectoryCli.test.ts](tests/boundary/cli/appleBundleDirectoryCli.test.ts)
- [tests/boundary/cli/appleContainerRootCli.test.ts](tests/boundary/cli/appleContainerRootCli.test.ts)
- [tests/boundary/cli/webScriptSelectionCli.test.ts](tests/boundary/cli/webScriptSelectionCli.test.ts)
- [tests/boundary/filesystem/android/application.test.ts](tests/boundary/filesystem/android/application.test.ts)
- [tests/boundary/filesystem/appleApplication.test.ts](tests/boundary/filesystem/appleApplication.test.ts)
- [tests/boundary/filesystem/artifactComparison.test.ts](tests/boundary/filesystem/artifactComparison.test.ts)
- [tests/boundary/filesystem/artifactInventoryEntryOrder.test.ts](tests/boundary/filesystem/artifactInventoryEntryOrder.test.ts)
- [tests/boundary/filesystem/asarSelectedCompanion.test.ts](tests/boundary/filesystem/asarSelectedCompanion.test.ts)
- [tests/boundary/filesystem/harmony/application.test.ts](tests/boundary/filesystem/harmony/application.test.ts)
- [tests/boundary/filesystem/safeOutputTree.test.ts](tests/boundary/filesystem/safeOutputTree.test.ts)
- [tests/boundary/filesystem/webScriptExport.test.ts](tests/boundary/filesystem/webScriptExport.test.ts)
- [tests/boundary/mcp/artifactMcp.test.ts](tests/boundary/mcp/artifactMcp.test.ts)
- [tests/boundary/mcp/mobileApplicationGraphMcp.test.ts](tests/boundary/mcp/mobileApplicationGraphMcp.test.ts)
- [tests/boundary/mcp/webScriptSelectionMcp.test.ts](tests/boundary/mcp/webScriptSelectionMcp.test.ts)
- [tests/boundary/providers/native/artifactProvider.archiveSafety.test.ts](tests/boundary/providers/native/artifactProvider.archiveSafety.test.ts)
- [tests/boundary/providers/native/artifactProvider.directoryErrors.test.ts](tests/boundary/providers/native/artifactProvider.directoryErrors.test.ts)
- [tests/boundary/providers/native/artifactProvider.extractionCompleteness.test.ts](tests/boundary/providers/native/artifactProvider.extractionCompleteness.test.ts)
- [tests/boundary/providers/native/artifactProvider.failureDetail.test.ts](tests/boundary/providers/native/artifactProvider.failureDetail.test.ts)
- [tests/fixtures/artifactEntryOrder.ts](tests/fixtures/artifactEntryOrder.ts)
- [tests/fixtures/zipNames.ts](tests/fixtures/zipNames.ts)
- [tests/support/applicationSessionFixture.ts](tests/support/applicationSessionFixture.ts)

</details>



## Purpose and Scope
This page details REA's mechanisms for scanning, classifying, and extracting artifacts. It covers the `ArtifactInventory` scanning and classification pipelines [src/artifacts/inventory/scanCanonical.ts:65-80](), authorized inventory and integrity policies [src/artifacts/inventory/types.ts:18](), entry ordering determinism via Unicode code-point sorting [src/artifacts/inventory/ArtifactGraphConstruction.ts:18](), artifact comparison semantics [src/domain/artifactComparison.ts:118-121](), safe `extractArtifact` execution and output trees [src/artifacts/SafeOutputTree.ts:98-146](), mobile and desktop application anatomy projections (`appleApplication.ts`, `harmonyApplication.ts`), and the underlying artifact tool contracts and CLI command bindings.

---

## Artifact Inventory and Scanning
The core of artifact inventory is orchestrated by `scanCanonicalArtifactInventoryInScope` [src/artifacts/inventory/scanCanonical.ts:65-80](), which resolves file or directory metadata via `lstat` [src/artifacts/inventory/scanCanonical.ts:112-112](), classifies root formats through `classifyAndHashRootForInventory` [src/artifacts/inventory/classify.ts:91-105](), instantiates the appropriate container or archive reader via `createReader` [src/artifacts/inventory/reader.ts](), and drives `scanReader` [src/artifacts/inventory/scanReader.ts]() to build a content-addressed graph.

During traversal, each file or directory entry generates a `MutableOccurrence` via `createOccurrence` [src/artifacts/inventory/ArtifactGraphConstruction.ts:103-111](). Container suffixes (such as `.asar` or ZIP package variants) are validated, and directory structures are materialized deterministically using `materializeDirectoryNodes` [src/artifacts/inventory/scanCanonical.ts:34](). Resource ownership and cleanup are governed by `ArtifactResourceScope` [src/artifacts/ArtifactResourceScope.ts]().

Title: Artifact Inventory Scan and Graph Construction Architecture
```mermaid
graph TD
    subgraph "ScanningEntrypoint"
        A["scanCanonicalArtifactInventoryInScope"] --> B["lstat"]
        B --> C["classifyAndHashRootForInventory"]
        C --> D["createReader"]
        D --> E["scanReader"]
    end

    subgraph "GraphConstruction"
        E --> F["createOccurrence"]
        F --> G["MutableOccurrence"]
        G --> H["materializeDirectoryNodes"]
        H --> I["compareUnicodeCodePoints"]
        I --> J["ArtifactNode"]
    end

    subgraph "EvidenceAndInspection"
        J --> K["buildInventorySnapshot"]
        K --> L["ArtifactInventorySnapshot"]
    end
```
Sources:
- [src/artifacts/inventory/scanCanonical.ts:65-80]()
- [src/artifacts/inventory/scanCanonical.ts:112-112]()
- [src/artifacts/inventory/classify.ts:91-105]()
- [src/artifacts/inventory/scanReader.ts]()
- [src/artifacts/inventory/ArtifactGraphConstruction.ts:103-111]()
- [src/artifacts/inventory/ArtifactGraphConstruction.ts:18]()

---

## Authorized Inventory and Integrity Policy
The artifact inspection tool contract accepts an `integrity_policy` defined by `ArtifactIntegrityPolicyName` [src/artifacts/extraction/ArtifactExtraction.ts:80-80](). By default, REA enforces strict integrity, causing inventory operations to reject hash mismatches or corrupt internal entries. 

Alternatively, a `"record-and-continue"` policy captures integrity contradictions as `IntegrityContradiction` entities [src/domain/artifactGraph.ts:198-210]() without aborting the scan. The resulting inventory is verified against expected schemas using `parseArtifactInventoryEvidence` [src/domain/artifactInventoryEvidence.ts:106-114](), ensuring that downstream comparison and analysis tools consume cryptographically authenticated evidence payloads.

Sources:
- [src/artifacts/extraction/ArtifactExtraction.ts:80-80]()
- [src/domain/artifactGraph.ts:198-210]()
- [src/domain/artifactInventoryEvidence.ts:106-114]()

---

## Entry Ordering Determinism
To guarantee reproducible `artifact_id` and `manifest_id` hashes across different host operating systems and traversal interleavings, REA enforces strict entry ordering determinism. 

Directory child entries are sorted via `compareUnicodeCodePoints` [src/artifacts/inventory/ArtifactGraphConstruction.ts:18]() rather than host-dependent locales. `materializeDirectoryNodes` processes directories in deterministic order so that child content hashes are fully computed and bubbled up before parent directory nodes are hashed. Case-distinct prefixes and paths are preserved separately without implicitly generating malformed parent descriptors, as verified in boundary test suites (`tests/boundary/filesystem/artifactInventoryEntryOrder.test.ts`).

Sources:
- [src/artifacts/inventory/ArtifactGraphConstruction.ts:18]()
- [tests/boundary/filesystem/artifactInventoryEntryOrder.test.ts]()

---

## Artifact Comparison
Artifact comparison is implemented by `compareArtifacts` [src/domain/artifactComparison.ts:118-121](), which accepts two independent evidence payloads. It parses and validates both inventories via `parseArtifactInventoryEvidence` [src/domain/artifactInventoryEvidence.ts:106-114](), verifies coverage completeness (`hasCompleteInventoryCoverage`) [src/domain/artifactInventoryEvidence.ts:13-16](), and performs path-based diffing across multiple dimensions (content, kind, format, size, executable status, relations, metadata, availability, and integrity).

The comparison engine generates an `ArtifactComparisonResult` governed by `artifactComparisonResultSchema` [src/domain/artifactComparison.ts:77-93](), containing summary statistics (`unchanged`, `added`, `removed`, `changed`, `unknown`, `contradiction`) [src/domain/artifactComparison.ts:81-88]() and detailed change entries with cross-citations to both observation evidence IDs.

Sources:
- [src/domain/artifactComparison.ts:77-93]()
- [src/domain/artifactComparison.ts:81-88]()
- [src/domain/artifactComparison.ts:118-121]()
- [src/domain/artifactInventoryEvidence.ts:106-114]()
- [src/domain/artifactInventoryEvidence.ts:13-16]()

---

## Artifact Extraction and Safe Output Trees
The artifact extraction pipeline is driven by `extractArtifact` [src/artifacts/extraction/ArtifactExtraction.ts:85-94](), which validates source bounds, runs inventory classification (`scanArtifactInventoryForExtractionInScope`) [src/artifacts/extraction/ArtifactExtraction.ts:106-123](), and materializes selected occurrences into an exclusively owned output tree via `SafeOutputTree.create` [src/artifacts/SafeOutputTree.ts:98-146]().

`SafeOutputTree` enforces security guarantees by creating destination directories with restricted permissions (`mode 0o700`) [src/artifacts/SafeOutputTree.ts:106-106](), validating path identities against symlink substitution races, and ensuring rollback safety upon extraction failure.

Title: Artifact Extraction and Safe Output Tree Pipeline
```mermaid
graph TD
    subgraph "ExtractionInput"
        A["extractArtifact"] --> B["extractArtifactInScope"]
        B --> C["scanArtifactInventoryForExtractionInScope"]
    end

    subgraph "SafeOutputTreeMaterialization"
        C --> D["SafeOutputTree.create"]
        D --> E["resolveDestination"]
        E --> F["mkdir mode 0o700"]
        F --> G["readDirectoryIdentity"]
        G --> H["materializedSafeOutputFile"]
    end

    subgraph "ResultProjection"
        H --> I["ArtifactExtractionResult"]
    end
```
Sources:
- [src/artifacts/extraction/ArtifactExtraction.ts:85-94]()
- [src/artifacts/extraction/ArtifactExtraction.ts:106-123]()
- [src/artifacts/SafeOutputTree.ts:98-146]()
- [src/artifacts/SafeOutputTree.ts:106-106]()

---

## Mobile and Desktop Application Anatomy Projections (Apple, Android, Harmony)
REA projects application-specific container structures into high-level logical representations without executing untrusted target code:
- **Apple Applications (`appleApplication.ts`)**: `projectAppleInventory` parses inventory sets to identify `.app` bundles, frameworks, plug-ins, system extensions, launchd plists, and bridge candidates (`projectAppleInventory`) [src/domain/apple/appleApplication.ts:106-108]().
- **HarmonyOS Applications (`harmonyApplication.ts`)**: `projectHarmonyInventory` projects `.hap`, `.hsp`, and `.app-pack` inventories into manifests, bytecode modules, resources, native libraries, and N-API bridge candidates (`projectHarmonyInventory`) [src/domain/harmony/harmonyApplication.ts:83-86]().
- **Android Applications (`androidApplication.ts`)**: Identifies APK package structures, DEX bytecode, native libraries, and resources via graph projection modules.

Sources:
- [src/domain/apple/appleApplication.ts:106-108]()
- [src/domain/harmony/harmonyApplication.ts:83-86]()
- [src/domain/android/androidApplication.ts]()

---

## Artifact Tool Contracts and CLI Command Surface
Artifact capabilities are exposed through official tool contracts and CLI command bindings. The tool contracts (such as `inspect_artifact` and `extract_artifact`) define strict input/output schemas for agent interaction. The corresponding CLI command group (`registerArtifactCommands`) exposes these facilities directly via the REA command-line interface.

Sources:
- [src/artifacts/extraction/ArtifactExtraction.ts:67-82]()
- [src/artifacts/SafeOutputTree.ts:66-88]()

---

# Page: Binary Target Resolution

# Binary Target Resolution

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/BinaryTargetResolver.ts](src/application/BinaryTargetResolver.ts)
- [src/application/binary/TargetFormatVocabularies.test.ts](src/application/binary/TargetFormatVocabularies.test.ts)
- [src/domain/binaryTarget.test.ts](src/domain/binaryTarget.test.ts)
- [src/domain/binaryTarget.ts](src/domain/binaryTarget.ts)
- [src/domain/binaryTargetTypes.ts](src/domain/binaryTargetTypes.ts)
- [src/domain/dosMz.test.ts](src/domain/dosMz.test.ts)
- [src/domain/dosMz.ts](src/domain/dosMz.ts)
- [src/domain/liveBinaryTargetSummary.ts](src/domain/liveBinaryTargetSummary.ts)
- [src/domain/peMachine.ts](src/domain/peMachine.ts)
- [src/ghidra/GhidraDosSnapshot.test.ts](src/ghidra/GhidraDosSnapshot.test.ts)
- [src/ghidra/GhidraDosSnapshot.ts](src/ghidra/GhidraDosSnapshot.ts)
- [src/ghidra/GhidraLoadImage.fixture.ts](src/ghidra/GhidraLoadImage.fixture.ts)
- [src/ghidra/GhidraLoadImageValues.test.ts](src/ghidra/GhidraLoadImageValues.test.ts)
- [src/ghidra/GhidraLoadImageValues.ts](src/ghidra/GhidraLoadImageValues.ts)
- [tests/boundary/filesystem/binaryTarget.test.ts](tests/boundary/filesystem/binaryTarget.test.ts)
- [tests/boundary/mcp/gamecubeDolSessionMcp.test.ts](tests/boundary/mcp/gamecubeDolSessionMcp.test.ts)

</details>



Binary target resolution identifies, validates, and classifies local files or application bundles prior to ingestion by analysis providers. This layer ensures deterministic argument passing, avoiding interactive UI prompts (such as architecture selection for universal binaries) that would otherwise block automated MCP agents.

## Purpose and Scope

The target resolution subsystem spans the application and domain layers (`src/application/BinaryTargetResolver.ts` [src/application/BinaryTargetResolver.ts:1-1558](), `src/application/AppBundleExecutable.ts` [src/application/AppBundleExecutable.ts:1-582](), and `src/domain/binaryTarget.ts` [src/domain/binaryTarget.ts:1-859]()). Its scope includes absolute path canonicalization, app bundle discovery, file format identification across ELF, PE, Mach-O (thin and universal FAT), DOS MZ/COM, raw binaries, and packages, alongside SHA-256 hashing and safety constraint validations.

Sources: [src/application/BinaryTargetResolver.ts:1-1558](), [src/application/AppBundleExecutable.ts:1-582](), [src/domain/binaryTarget.ts:1-859]()

## The BinaryTarget and ExecutableMetadata Interfaces

Resolution outputs a `BinaryTarget` [src/domain/binaryTargetTypes.ts:151-230]() object, which serves as a canonical contract between resolver logic and analysis providers. Structured executable properties are derived from `ExecutableMetadata` [src/domain/binaryTarget.ts:48-103]().

| Property | Type | Description |
| :--- | :--- | :--- |
| `path` | `string` | Canonical absolute path to the file. |
| `sourcePath` | `string` | Original path provided by the caller, if distinct from `path`. |
| `bundleInfoPlist` | `string` | Path to `Info.plist` if resolved from an app bundle. |
| `sha256` | `string` | Deterministic SHA-256 hash of file contents. |
| `kind` | `"executable" \| "database" \| "archive" \| "artifact"` | High-level classification of the target. |
| `format` | `"mach-o" \| "elf" \| "pe" \| "dos-mz" \| "dos-com" \| ...` | Detected container or artifact format. |
| `architecture` | `BinaryArchitecture` | Selected CPU slice for executables. |
| `availableArchitectures` | `readonly BinaryArchitecture[]` | All architectures found in multi-architecture files. |
| `executableRole` | `"application" \| "shared-library" \| "non-executable"` | PE executable role classification. |
| `managed` | `boolean` | Indicates whether a PE binary is a managed (.NET) assembly. |

Sources: [src/domain/binaryTargetTypes.ts:151-230](), [src/domain/binaryTarget.ts:48-103]()

## Resolution Workflow and Data Flow

The entry point function `parseBinaryTarget` [src/application/BinaryTargetResolver.ts:172-195]() processes input paths and options (`BinaryTargetResolverOptions` [src/application/BinaryTargetResolver.ts:152-163]()) to produce validated target objects.

Title: "BinaryTargetResolutionCodeArchitectureDataFlow"
```mermaid
graph TD
    "inputString"["parseBinaryTarget"] --> "validatePath"["localPathStringSchema.safeParse"]
    "validatePath" --> "canonicalize"["absoluteCallerPath and realpath"]
    "canonicalize" --> "checkBundle"{"resolveAppBundleExecutable"}
    
    "checkBundle" -- "Bundle" --> "parsePlist"["parseXmlPropertyList / decodeBinaryPlist"]
    "parsePlist" --> "extractExec"["CFBundleExecutable"]
    "extractExec" --> "openFile"["withOwnedRegularFile"]
    
    "checkBundle" -- "Raw/Other" --> "formatHintCheck"{"options.formatHint"}
    "formatHintCheck" -- "raw-binary" --> "admitRaw"["admitRawBinary"]
    "formatHintCheck" -- "dos-com" --> "dosCom"["validateDosComLength"]
    "formatHintCheck" -- "Standard" --> "openFile"
    
    "admitRaw" --> "constructTarget"["BinaryTarget"]
    "dosCom" --> "constructTarget"
    
    "openFile" --> "parseHeader"["parseExecutableHeader"]
    "parseHeader" --> "constructTarget"
    
    "constructTarget" --> "resultOut"["Result<BinaryTarget>"]

    style "inputString" fill:none,stroke:#333,stroke-width:2px
    style "validatePath" fill:none,stroke:#333,stroke-width:2px
    style "canonicalize" fill:none,stroke:#333,stroke-width:2px
    style "checkBundle" fill:none,stroke:#333,stroke-width:2px
    style "parsePlist" fill:none,stroke:#333,stroke-width:2px
    style "extractExec" fill:none,stroke:#333,stroke-width:2px
    style "openFile" fill:none,stroke:#333,stroke-width:2px
    style "formatHintCheck" fill:none,stroke:#333,stroke-width:2px
    style "admitRaw" fill:none,stroke:#333,stroke-width:2px
    style "dosCom" fill:none,stroke:#333,stroke-width:2px
    style "openFile" fill:none,stroke:#333,stroke-width:2px
    style "parseHeader" fill:none,stroke:#333,stroke-width:2px
    style "constructTarget" fill:none,stroke:#333,stroke-width:2px
    style "resultOut" fill:none,stroke:#333,stroke-width:2px
```
Sources: [src/application/BinaryTargetResolver.ts:152-195](), [src/application/AppBundleExecutable.ts:1-582]()

## App Bundle Resolution (macOS/iOS)

When inputs reference application bundles (e.g., directories ending in `.app`), `resolveAppBundleExecutable` locates the primary executable payload.

1. **Layout Detection**: Scans for standard paths such as `Contents/Info.plist` (macOS) or root `Info.plist` (iOS style or unpacked IPAs), including iOS macOS wrapper structures [src/application/AppBundleExecutable.ts:28-44]().
2. **Plist Parsing**: Reads and decodes property lists using XML or binary plist decoding routines [src/application/AppBundleExecutable.ts:91-97]().
3. **Executable Extraction**: Reads the `CFBundleExecutable` string property to identify the binary filename.
4. **Security Enforcement**: Validates path confinement to guarantee resolved paths remain strictly inside authorized bundle directories, preventing directory traversal via symlinks [tests/boundary/filesystem/binaryTarget.test.ts:180-210]().

Sources: [src/application/AppBundleExecutable.ts:28-140](), [tests/boundary/filesystem/binaryTarget.test.ts:180-210]()

## Header Parsing and Architecture Selection

`parseExecutableHeader` [src/domain/binaryTarget.ts:124-149]() parses executable headers without performing I/O.

### Supported Executable Formats
* **ELF**: Identified by magic bytes `0x7f, 0x45, 0x4c, 0x46` [src/domain/binaryTarget.ts:131-135](). Parsed via `parseElf` [src/domain/binaryTarget.ts:135]().
* **PE (Windows)**: Identified by `MZ` (`0x4d, 0x5a`) magic bytes [src/domain/binaryTarget.ts:136-140](). Parsed via `parseMzExecutableMetadata` [src/domain/binaryTarget.ts:137]() using `decodePeMachine` [src/domain/peMachine.ts:51-60]() and `readPeOptionalHeader` [src/domain/peMachine.ts:92-116]().
* **Thin Mach-O**: Identified by Mach-O magic numbers [src/domain/binaryTarget.ts:142-143](). Parsed via `parseThinMachO` [src/domain/binaryTarget.ts:154-192]().
* **FAT Mach-O (Universal)**: Identified via container header validation (`readFatContainerHeader`) [src/domain/binaryTarget.ts:144-147](). `parseFatMachO` selects slices matching host preferences.

Title: "ExecutableHeaderParsingAndArchitectureCodeEntities"
```mermaid
graph TD
    "bytesInput"["parseExecutableHeader"] --> "checkMagic"{"claimsExecutableHeader"}
    
    "checkMagic" -- "0x7f454c46" --> "parseElf"["parseElf"]
    "checkMagic" -- "0x4d5a" --> "parseMz"["parseMzExecutableMetadata"]
    "checkMagic" -- "ThinMachO" --> "parseThin"["parseThinMachO"]
    "checkMagic" -- "UniversalFat" --> "parseFat"["parseFatMachO"]
    
    "parseFat" --> "hostPref"["hostArchitecture preference"]
    "hostPref" --> "sliceSelect"["UniversalMachOSlice selection"]
    
    "parseElf" --> "metaOut"["ExecutableMetadata"]
    "parseMz" --> "metaOut"
    "parseThin" --> "metaOut"
    "sliceSelect" --> "metaOut"

    style "bytesInput" fill:none,stroke:#333,stroke-width:2px
    style "checkMagic" fill:none,stroke:#333,stroke-width:2px
    style "parseElf" fill:none,stroke:#333,stroke-width:2px
    style "parseMz" fill:none,stroke:#333,stroke-width:2px
    style "parseThin" fill:none,stroke:#333,stroke-width:2px
    style "parseFat" fill:none,stroke:#333,stroke-width:2px
    style "hostPref" fill:none,stroke:#333,stroke-width:2px
    style "sliceSelect" fill:none,stroke:#333,stroke-width:2px
    style "metaOut" fill:none,stroke:#333,stroke-width:2px
```
Sources: [src/domain/binaryTarget.ts:109-192](), [src/domain/peMachine.ts:51-116]()

## SHA-256 Hashing and Target Summaries

Streaming reads over file handles calculate SHA-256 cryptographic hashes via Node.js `node:crypto` (`createHash`) [src/application/BinaryTargetResolver.ts:28-29](). These hashes form deterministic stable identities utilized by session layers to track active target state. Wire payloads are governed by `liveBinaryTargetSummarySchema` [src/domain/liveBinaryTargetSummary.ts:123-126]().

Sources: [src/application/BinaryTargetResolver.ts:28-29](), [src/domain/liveBinaryTargetSummary.ts:123-126]()

## Safety Checks, File Admission, and Error Handling

Resolution implements rigorous safety controls:
* **Filesystem Access**: Enforces read permission verification (`constants.R_OK`) and absolute path resolution using `realpath` [src/application/BinaryTargetResolver.ts:29]().
* **Error Classification**: Invalid paths, directory mismatches, or unsupported headers yield typed errors such as `BinaryTargetError` [src/domain/configurationErrors.js]() and `AnalysisCancelledError` [src/application/BinaryTargetResolver.ts:38](), which project safely to CLI and MCP outputs.

Sources: [src/application/BinaryTargetResolver.ts:28-38](), [src/domain/configurationErrors.js]()

---

# Page: Web, JavaScript and Runtime Observation

# Web, JavaScript and Runtime Observation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/CdpCaptureEventBodyShapes.ts](src/browser/CdpCaptureEventBodyShapes.ts)
- [src/browser/CdpCaptureEventHandlers.ts](src/browser/CdpCaptureEventHandlers.ts)
- [src/browser/CdpCaptureEventState.ts](src/browser/CdpCaptureEventState.ts)
- [src/browser/CdpCaptureEvents.eventBudget.test.ts](src/browser/CdpCaptureEvents.eventBudget.test.ts)
- [src/browser/CdpCaptureEvents.redirectBodyShape.test.ts](src/browser/CdpCaptureEvents.redirectBodyShape.test.ts)
- [src/browser/CdpCaptureEvents.shapeBudget.test.ts](src/browser/CdpCaptureEvents.shapeBudget.test.ts)
- [src/browser/CdpCaptureEvents.ts](src/browser/CdpCaptureEvents.ts)
- [src/browser/CdpConnection.ts](src/browser/CdpConnection.ts)
- [src/browser/CdpObservationSession.ts](src/browser/CdpObservationSession.ts)
- [src/browser/CdpSafeMetadata.test.ts](src/browser/CdpSafeMetadata.test.ts)
- [src/browser/CdpSafeMetadata.ts](src/browser/CdpSafeMetadata.ts)
- [src/domain/browserSession.ts](src/domain/browserSession.ts)
- [src/domain/javascript/electronStaticAnalysisIdentity.test.ts](src/domain/javascript/electronStaticAnalysisIdentity.test.ts)
- [src/domain/javascript/javascriptCommonJsAssignAppPath.test.ts](src/domain/javascript/javascriptCommonJsAssignAppPath.test.ts)
- [src/domain/javascript/javascriptCommonJsExportReceivers.ts](src/domain/javascript/javascriptCommonJsExportReceivers.ts)
- [src/domain/javascript/javascriptElectronAppPathChanges.ts](src/domain/javascript/javascriptElectronAppPathChanges.ts)
- [src/domain/javascript/javascriptElectronMemberWrites.ts](src/domain/javascript/javascriptElectronMemberWrites.ts)
- [src/domain/javascript/javascriptMemberMutationCoverage.test.ts](src/domain/javascript/javascriptMemberMutationCoverage.test.ts)
- [src/domain/javascript/javascriptSemanticAmbientWrites.test.ts](src/domain/javascript/javascriptSemanticAmbientWrites.test.ts)
- [src/domain/javascript/javascriptSemanticAmbientWrites.ts](src/domain/javascript/javascriptSemanticAmbientWrites.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.export_lifetimes.test.ts](src/domain/javascript/javascriptSemanticAnalysis.export_lifetimes.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.provenance_limits.test.ts](src/domain/javascript/javascriptSemanticAnalysis.provenance_limits.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.reference_lifetimes.test.ts](src/domain/javascript/javascriptSemanticAnalysis.reference_lifetimes.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.require_links.test.ts](src/domain/javascript/javascriptSemanticAnalysis.require_links.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.scope_depth.test.ts](src/domain/javascript/javascriptSemanticAnalysis.scope_depth.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.structure.test.ts](src/domain/javascript/javascriptSemanticAnalysis.structure.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.ts](src/domain/javascript/javascriptSemanticAnalysis.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.typed_array_references.test.ts](src/domain/javascript/javascriptSemanticAnalysis.typed_array_references.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.unions.test.ts](src/domain/javascript/javascriptSemanticAnalysis.unions.test.ts)
- [src/domain/javascript/javascriptSemanticCallResolution.test.ts](src/domain/javascript/javascriptSemanticCallResolution.test.ts)
- [src/domain/javascript/javascriptSemanticCallResolution.ts](src/domain/javascript/javascriptSemanticCallResolution.ts)
- [src/domain/javascript/javascriptSemanticChildProcesses.test.ts](src/domain/javascript/javascriptSemanticChildProcesses.test.ts)
- [src/domain/javascript/javascriptSemanticIr.ts](src/domain/javascript/javascriptSemanticIr.ts)
- [src/domain/javascript/javascriptSemanticMemberMutations.ts](src/domain/javascript/javascriptSemanticMemberMutations.ts)
- [src/domain/javascript/javascriptSemanticMutationInitializers.test.ts](src/domain/javascript/javascriptSemanticMutationInitializers.test.ts)
- [src/domain/javascript/javascriptSemanticMutationInitializers.ts](src/domain/javascript/javascriptSemanticMutationInitializers.ts)
- [src/domain/javascript/javascriptSemanticProjection.ts](src/domain/javascript/javascriptSemanticProjection.ts)
- [src/domain/javascript/javascriptSemanticPropertyPaths.test.ts](src/domain/javascript/javascriptSemanticPropertyPaths.test.ts)
- [src/domain/javascript/javascriptSemanticPropertyPaths.ts](src/domain/javascript/javascriptSemanticPropertyPaths.ts)
- [src/domain/javascript/javascriptSemanticReturnedReferences.ts](src/domain/javascript/javascriptSemanticReturnedReferences.ts)
- [src/domain/javascript/javascriptSemanticReturns.ts](src/domain/javascript/javascriptSemanticReturns.ts)
- [src/domain/javascript/javascriptSemanticState.ts](src/domain/javascript/javascriptSemanticState.ts)
- [src/domain/javascript/javascriptSemanticTypedArrays.ts](src/domain/javascript/javascriptSemanticTypedArrays.ts)
- [src/domain/javascript/javascriptSemanticValues.ts](src/domain/javascript/javascriptSemanticValues.ts)
- [src/domain/javascript/javascriptStaticAnalysis.mapEndpoints.test.ts](src/domain/javascript/javascriptStaticAnalysis.mapEndpoints.test.ts)
- [src/domain/jsonShape.admission.test.ts](src/domain/jsonShape.admission.test.ts)
- [src/domain/jsonShape.test.ts](src/domain/jsonShape.test.ts)
- [src/domain/jsonShape.ts](src/domain/jsonShape.ts)
- [src/domain/webMcpDiscovery.ts](src/domain/webMcpDiscovery.ts)
- [src/domain/webScreenshot.ts](src/domain/webScreenshot.ts)
- [tests/acceptance/applications/exportedFunctionBindingsCli.test.ts](tests/acceptance/applications/exportedFunctionBindingsCli.test.ts)
- [tests/acceptance/applications/javascriptChildHandleOwnership.test.ts](tests/acceptance/applications/javascriptChildHandleOwnership.test.ts)
- [tests/acceptance/applications/javascriptReturnedAppPathChanges.test.ts](tests/acceptance/applications/javascriptReturnedAppPathChanges.test.ts)
- [tests/acceptance/applications/javascriptWorkerUrlCli.test.ts](tests/acceptance/applications/javascriptWorkerUrlCli.test.ts)
- [tests/boundary/browser/browserLifecycleFollowup.test.ts](tests/boundary/browser/browserLifecycleFollowup.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.indexed_db.test.ts](tests/boundary/browser/cdpBrowserProvider.indexed_db.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.lifecycle_failures.test.ts](tests/boundary/browser/cdpBrowserProvider.lifecycle_failures.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.network.test.ts](tests/boundary/browser/cdpBrowserProvider.network.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.redirectErrors.test.ts](tests/boundary/browser/cdpBrowserProvider.redirectErrors.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.sensitive_data.test.ts](tests/boundary/browser/cdpBrowserProvider.sensitive_data.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.timelineEvents.test.ts](tests/boundary/browser/cdpBrowserProvider.timelineEvents.test.ts)
- [tests/boundary/browser/cdpConnection.test.ts](tests/boundary/browser/cdpConnection.test.ts)
- [tests/boundary/browser/cdpJsonShapeComparison.test.ts](tests/boundary/browser/cdpJsonShapeComparison.test.ts)
- [tests/boundary/browser/cdpObservationResourceTypes.test.ts](tests/boundary/browser/cdpObservationResourceTypes.test.ts)
- [tests/boundary/browser/cdpObservationWindowBuffer.test.ts](tests/boundary/browser/cdpObservationWindowBuffer.test.ts)
- [tests/boundary/browser/cdpObservationWindowScope.test.ts](tests/boundary/browser/cdpObservationWindowScope.test.ts)
- [tests/boundary/cli/javascriptLogicalChainScaling.test.ts](tests/boundary/cli/javascriptLogicalChainScaling.test.ts)
- [tests/fixtures/fakeCdpBrowser.ts](tests/fixtures/fakeCdpBrowser.ts)
- [tests/fixtures/fakeCdpBrowserEvents.ts](tests/fixtures/fakeCdpBrowserEvents.ts)
- [tests/fixtures/fakeCdpBrowserResults.ts](tests/fixtures/fakeCdpBrowserResults.ts)
- [tests/fixtures/fakeCdpBrowserTypes.ts](tests/fixtures/fakeCdpBrowserTypes.ts)

</details>



## Purpose and scope

This parent page maps REA’s web and runtime analysis lane: CDP browser observation, Playwright and Electron scenarios, JavaScript static and semantic analysis, application workflows, network captures and script export, and agent environments. It connects observations from running applications with analysis of their JavaScript artifacts; the child pages cover implementation details. [src/browser/CdpObservationSession.ts:74-90]() [src/domain/javascript/javascriptSemanticAnalysis.ts:186-186]()

Sources: [src/browser/CdpObservationSession.ts:74-90]() [src/domain/javascript/javascriptSemanticAnalysis.ts:186-186]()

## CDP Browser Observation

REA’s CDP observation path uses `CdpConnection` to send protocol commands and receive events. `observeCdpSession` enables page, network, and performance events, then records a bounded observation window and returns a timeline, completeness information, and limitations. [src/browser/CdpConnection.ts:25-33]() [src/browser/CdpObservationSession.ts:74-90]() [src/browser/CdpObservationSession.ts:96-116]() [src/browser/CdpObservationSession.ts:165-190]()

Capture-event handling also records sanitized script metadata, including declared source-map URLs. `safeResponseMetadata` projects an allowlisted subset of response metadata rather than retaining raw headers. For details, see [CDP Browser Observation](#6.1). [src/browser/CdpCaptureEventHandlers.ts:75-148]() [src/browser/CdpSafeMetadata.ts:15-24]()

### Diagram: CDP Browser Observation Pipeline

```mermaid
graph TD
    BrowserObservation["Natural language: observe a running browser"] -->|"attaches through"| CdpConnection["CdpConnection"]
    CdpConnection -->|"commands and events"| ObserveSession["observeCdpSession"]
    ObserveSession -->|"arms and collects"| CaptureTimeline["TimelineCapture"]
    CaptureTimeline -->|"returns"| WebObservationSession["WebObservationSession"]
    CaptureEvents["CDP scriptParsed and response events"] -->|"projects safe metadata"| SafeResponseMetadata["safeResponseMetadata"]
```

Sources: [src/browser/CdpConnection.ts:25-33]() [src/browser/CdpObservationSession.ts:74-90]() [src/browser/CdpObservationSession.ts:96-116]() [src/browser/CdpObservationSession.ts:165-190]() [src/browser/CdpCaptureEventHandlers.ts:75-148]() [src/browser/CdpSafeMetadata.ts:15-24]()

## Scenario Capture (Playwright and Electron)

Scenario capture is the active counterpart to CDP observation: it is the lane for reproducible browser and Electron interactions, sessions, events, and artifacts. For implementation details, including the Playwright provider and Electron inspection boundary, see [Scenario Capture (Playwright and Electron)](#6.2).

Sources: [src/browser/CdpObservationSession.ts:74-90]() [src/browser/CdpObservationSession.ts:145-179]()

### Diagram: Scenario Capture and Runtime Observation

```mermaid
graph TD
    UserScenario["Natural language: reproduce an application workflow"] -->|"browser scenario"| PlaywrightProvider["PlaywrightBrowserScenarioProvider"]
    UserScenario -->|"Electron scenario"| ElectronProvider["Electron active provider and hook"]
    PlaywrightProvider -->|"records"| ScenarioSession["Scenario sessions, events, and artifacts"]
    ElectronProvider -->|"inspects"| ElectronScope["Electron file scope"]
    ScenarioSession -->|"can inform"| RuntimeObservation["Runtime evidence"]
```

Sources: [src/browser/CdpObservationSession.ts:74-90]() [src/browser/CdpObservationSession.ts:145-179]()

## JavaScript Static and Semantic Analysis

REA’s JavaScript semantic analysis recovers bindings, aliases, and module links from parsed source. Its semantic projection collects callable identities and import/export relationships; the analysis state tracks scopes, bindings, member effects, and resource limits. Semantic value evaluation and mutation handling support reasoning about values and writes without treating the analysis as runtime execution. [src/domain/javascript/javascriptSemanticAnalysis.ts:186-186]() [src/domain/javascript/javascriptSemanticProjection.ts:60-90]() [src/domain/javascript/javascriptSemanticProjection.ts:93-151]() [src/domain/javascript/javascriptSemanticState.ts:53-73]() [src/domain/javascript/javascriptSemanticState.ts:89-117]() [src/domain/javascript/javascriptSemanticValues.ts:82-90]()

This lane complements browser and scenario observations: static analysis describes relationships recoverable from source, while runtime observation records bounded evidence from a live target. For details, including AST inspection, semantic IR, bundler adapters, source maps, and analysis worker isolation, see [JavaScript Static and Semantic Analysis](#6.3). [src/browser/CdpObservationSession.ts:165-190]() [src/domain/javascript/javascriptSemanticProjection.ts:93-151]()

### Diagram: JavaScript Source to Semantic Entities

```mermaid
graph TD
    JavaScriptSource["Natural language: inspect a JavaScript artifact"] -->|"parsed and traversed by"| SemanticAnalysis["JavaScript semantic analysis"]
    SemanticAnalysis -->|"recovers"| SemanticBindings["JavaScriptSemanticBinding"]
    SemanticAnalysis -->|"collects"| SemanticCallables["JavaScriptSemanticCallable"]
    SemanticAnalysis -->|"projects"| ModuleLinks["JavaScriptSemanticModuleLink"]
    SemanticAnalysis -->|"tracks"| MemberEffects["JavaScriptSemanticMemberEffect"]
```

Sources: [src/domain/javascript/javascriptSemanticAnalysis.ts:186-186]() [src/domain/javascript/javascriptSemanticProjection.ts:60-90]() [src/domain/javascript/javascriptSemanticProjection.ts:93-151]() [src/domain/javascript/javascriptSemanticState.ts:53-73]() [src/domain/javascript/javascriptSemanticState.ts:89-117]()

## Application Workflows and Version Comparison

Application workflows connect artifact-level analysis and runtime evidence to higher-level questions about features and version changes. This is the lane for application graph projection, feature tracing, source-to-bundle comparison, reference-source classification, and Electron boundary call paths. For details, see [Application Workflows and Version Comparison](#6.4).

Sources: [src/domain/javascript/javascriptSemanticProjection.ts:93-151]() [src/domain/javascript/javascriptSemanticState.ts:151-163]()

### Diagram: Application Questions and Code Entities

```mermaid
graph TD
    ApplicationQuestion["Natural language: trace a feature across builds"] -->|"projects"| ApplicationGraph["Application graph projection"]
    ApplicationGraph -->|"connects"| ModuleLinks["JavaScriptSemanticModuleLink"]
    ApplicationGraph -->|"relates"| Callables["JavaScriptSemanticCallable"]
    VersionQuestion["Natural language: compare source and bundle"] -->|"uses"| SourceBundleComparison["compare_source_to_bundle"]
    SourceBundleComparison -->|"informs"| FeatureTrace["trace_application_feature"]
    VersionQuestion -->|"uses"| VersionComparison["compare_application_versions"]
```

Sources: [src/domain/javascript/javascriptSemanticProjection.ts:60-90]() [src/domain/javascript/javascriptSemanticProjection.ts:93-151]()

## Web Network Captures and Script Export

Network capture ingestion and script export provide another route from observed traffic to JavaScript artifacts for analysis. This child page covers historical HAR/qlog ingestion, the mitmproxy bridge, packet-capture outputs, publication and export services, source-map fetching, and the wakaru recovery provider. For details, see [Web Network Captures and Script Export](#6.5).

Sources: [src/browser/CdpCaptureEventHandlers.ts:75-148]() [src/browser/CdpSafeMetadata.ts:15-24]()

## Agent Environments and Environment State

Agent environments connect recorded sessions and application/API state to tools and evaluation environments. The child page covers environment state storage and views, write rules and gates, `EnvironmentStateExtraction`, and desktop task environments. For details, see [Agent Environments and Environment State](#6.6).

Sources: [src/browser/CdpObservationSession.ts:165-190]() [src/domain/javascript/javascriptSemanticState.ts:151-163]()

---

# Page: CDP Browser Observation

# CDP Browser Observation

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/browser/CdpAgentHints.integration.test.ts](src/browser/CdpAgentHints.integration.test.ts)
- [src/browser/CdpCaptureContextRetention.test.ts](src/browser/CdpCaptureContextRetention.test.ts)
- [src/browser/CdpCaptureDocuments.baseUrl.test.ts](src/browser/CdpCaptureDocuments.baseUrl.test.ts)
- [src/browser/CdpCaptureDocuments.test.ts](src/browser/CdpCaptureDocuments.test.ts)
- [src/browser/CdpCaptureDocuments.ts](src/browser/CdpCaptureDocuments.ts)
- [src/browser/CdpCaptureDomNamespaces.ts](src/browser/CdpCaptureDomNamespaces.ts)
- [src/browser/CdpCaptureEventBodyShapes.ts](src/browser/CdpCaptureEventBodyShapes.ts)
- [src/browser/CdpCaptureEventHandlers.ts](src/browser/CdpCaptureEventHandlers.ts)
- [src/browser/CdpCaptureEventHelpers.ts](src/browser/CdpCaptureEventHelpers.ts)
- [src/browser/CdpCaptureEventState.ts](src/browser/CdpCaptureEventState.ts)
- [src/browser/CdpCaptureEvents.eventBudget.test.ts](src/browser/CdpCaptureEvents.eventBudget.test.ts)
- [src/browser/CdpCaptureEvents.shapeBudget.test.ts](src/browser/CdpCaptureEvents.shapeBudget.test.ts)
- [src/browser/CdpCaptureEvents.ts](src/browser/CdpCaptureEvents.ts)
- [src/browser/CdpCaptureEvents.webSocketFrames.test.ts](src/browser/CdpCaptureEvents.webSocketFrames.test.ts)
- [src/browser/CdpCaptureStorage.test.ts](src/browser/CdpCaptureStorage.test.ts)
- [src/browser/CdpCaptureStorage.ts](src/browser/CdpCaptureStorage.ts)
- [src/browser/CdpCaptureStorageFingerprints.ts](src/browser/CdpCaptureStorageFingerprints.ts)
- [src/browser/CdpCaptureValues.ts](src/browser/CdpCaptureValues.ts)
- [src/browser/CdpConnection.ts](src/browser/CdpConnection.ts)
- [src/browser/CdpElectronInspection.test.ts](src/browser/CdpElectronInspection.test.ts)
- [src/browser/CdpElectronInspection.ts](src/browser/CdpElectronInspection.ts)
- [src/browser/CdpElectronScriptEvents.ts](src/browser/CdpElectronScriptEvents.ts)
- [src/browser/CdpElectronScriptMetadata.test.ts](src/browser/CdpElectronScriptMetadata.test.ts)
- [src/browser/CdpElectronScripts.ts](src/browser/CdpElectronScripts.ts)
- [src/browser/CdpObservationSession.ts](src/browser/CdpObservationSession.ts)
- [src/browser/CdpPageCapture.ts](src/browser/CdpPageCapture.ts)
- [src/browser/CdpPageCaptureScripts.ts](src/browser/CdpPageCaptureScripts.ts)
- [src/browser/CdpSafeMetadata.test.ts](src/browser/CdpSafeMetadata.test.ts)
- [src/browser/CdpSafeMetadata.ts](src/browser/CdpSafeMetadata.ts)
- [src/browser/CdpScreenshot.ts](src/browser/CdpScreenshot.ts)
- [src/browser/CdpScriptSourceCapture.ts](src/browser/CdpScriptSourceCapture.ts)
- [src/browser/CdpWebMcpDiscovery.ts](src/browser/CdpWebMcpDiscovery.ts)
- [src/domain/browserObservationSchemas.ts](src/domain/browserObservationSchemas.ts)
- [src/domain/browserSession.ts](src/domain/browserSession.ts)
- [src/domain/cdpObservationSchemas.ts](src/domain/cdpObservationSchemas.ts)
- [src/domain/javascript/electronObservation.ts](src/domain/javascript/electronObservation.ts)
- [src/domain/jsonShape.admission.test.ts](src/domain/jsonShape.admission.test.ts)
- [src/domain/jsonShape.test.ts](src/domain/jsonShape.test.ts)
- [src/domain/jsonShape.ts](src/domain/jsonShape.ts)
- [src/domain/webCaptureDiff.network.test.ts](src/domain/webCaptureDiff.network.test.ts)
- [src/domain/webCaptureDiff.resources.test.ts](src/domain/webCaptureDiff.resources.test.ts)
- [src/domain/webCaptureDiff.ts](src/domain/webCaptureDiff.ts)
- [src/domain/webInventory.test.ts](src/domain/webInventory.test.ts)
- [src/domain/webInventory.ts](src/domain/webInventory.ts)
- [src/domain/webMcpDiscovery.ts](src/domain/webMcpDiscovery.ts)
- [src/domain/webScreenshot.ts](src/domain/webScreenshot.ts)
- [tests/acceptance/browser/indexedDbVersionCliMcp.test.ts](tests/acceptance/browser/indexedDbVersionCliMcp.test.ts)
- [tests/acceptance/browser/webSocketOpcodeCliMcp.test.ts](tests/acceptance/browser/webSocketOpcodeCliMcp.test.ts)
- [tests/acceptance/tools/passiveCaptureCorrespondence.test.ts](tests/acceptance/tools/passiveCaptureCorrespondence.test.ts)
- [tests/boundary/browser/browserLifecycleFollowup.test.ts](tests/boundary/browser/browserLifecycleFollowup.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.document_script.test.ts](tests/boundary/browser/cdpBrowserProvider.document_script.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.indexed_db.test.ts](tests/boundary/browser/cdpBrowserProvider.indexed_db.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.lifecycle_failures.test.ts](tests/boundary/browser/cdpBrowserProvider.lifecycle_failures.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.network.test.ts](tests/boundary/browser/cdpBrowserProvider.network.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.redirectErrors.test.ts](tests/boundary/browser/cdpBrowserProvider.redirectErrors.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.sensitive_data.test.ts](tests/boundary/browser/cdpBrowserProvider.sensitive_data.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.storage_completeness.test.ts](tests/boundary/browser/cdpBrowserProvider.storage_completeness.test.ts)
- [tests/boundary/browser/cdpBrowserProvider.timelineEvents.test.ts](tests/boundary/browser/cdpBrowserProvider.timelineEvents.test.ts)
- [tests/boundary/browser/cdpConnection.test.ts](tests/boundary/browser/cdpConnection.test.ts)
- [tests/boundary/browser/cdpElectronProvider.test.ts](tests/boundary/browser/cdpElectronProvider.test.ts)
- [tests/boundary/browser/cdpJsonShapeComparison.test.ts](tests/boundary/browser/cdpJsonShapeComparison.test.ts)
- [tests/boundary/browser/cdpObservationResourceTypes.test.ts](tests/boundary/browser/cdpObservationResourceTypes.test.ts)
- [tests/boundary/browser/cdpObservationWindowBuffer.test.ts](tests/boundary/browser/cdpObservationWindowBuffer.test.ts)
- [tests/boundary/browser/cdpObservationWindowScope.test.ts](tests/boundary/browser/cdpObservationWindowScope.test.ts)
- [tests/boundary/browser/cdpScreenshotDocumentIdentity.test.ts](tests/boundary/browser/cdpScreenshotDocumentIdentity.test.ts)
- [tests/boundary/browser/cdpWebMcpCoverage.test.ts](tests/boundary/browser/cdpWebMcpCoverage.test.ts)
- [tests/boundary/browser/cdpWebMcpTransientIdentity.test.ts](tests/boundary/browser/cdpWebMcpTransientIdentity.test.ts)
- [tests/boundary/browser/webCaptureDiff.test.ts](tests/boundary/browser/webCaptureDiff.test.ts)
- [tests/boundary/browser/webSourceMapHttpStatus.test.ts](tests/boundary/browser/webSourceMapHttpStatus.test.ts)
- [tests/boundary/mcp/browserSourceCoordinates.test.ts](tests/boundary/mcp/browserSourceCoordinates.test.ts)
- [tests/boundary/mcp/scriptInventoryRace.test.ts](tests/boundary/mcp/scriptInventoryRace.test.ts)
- [tests/fixtures/fakeCdpBrowser.ts](tests/fixtures/fakeCdpBrowser.ts)
- [tests/fixtures/fakeCdpBrowserEvents.ts](tests/fixtures/fakeCdpBrowserEvents.ts)
- [tests/fixtures/fakeCdpBrowserResults.ts](tests/fixtures/fakeCdpBrowserResults.ts)
- [tests/fixtures/fakeCdpBrowserTypes.ts](tests/fixtures/fakeCdpBrowserTypes.ts)

</details>



## Purpose and Scope

This page details REA's capabilities for observing and analyzing web content via the Chrome DevTools Protocol (CDP). This includes discovering CDP endpoints and targets, managing target sessions, capturing page states and events, fingerprinting storage, taking screenshots, discovering WebMCP tools, redacting sensitive metadata, and diffing captured data. CDP page capture and V8 Inspector observation attach to an already-running target without launching it, driving actions, or evaluating target code.

Shipped browser observation surfaces include:
- `list_browser_targets` / `rea list-browser-targets`: Discovers all eligible page targets at the endpoint.
- `inspect_web_page` / `rea inspect-web-page`: Captures DOM structure, accessibility nodes, scripts, resources, network/console metadata, and storage fingerprints.
- `analyze_web_bundle` / `rea analyze-web-bundle`: Parses selected script artifacts without execution.
- `observe_web_session` / `rea observe-web-session`: Arms an observation window for external user actions.
- `discover_webmcp_tools` / `rea discover-webmcp-tools`: Inspects experimental WebMCP domain registrations.
- `compare_web_captures` / `rea compare-web-captures`: Compares passive captures or scenario runs.

Sources:
* [src/browser/CdpPageCapture.ts:38-50]()
* [src/browser/CdpConnection.ts:1-20]()

## CDP Endpoint and Target Discovery

REA connects to a running browser instance through its CDP endpoint. This endpoint is expected to be a local-only HTTP URL, typically on `127.0.0.1` or `::1` with an explicit port. Omitting the port is invalid, though an explicit default like `:80` remains valid. The endpoint discovery routine queries `/json/version` and `/json/list` to retrieve browser version details and available targets.

HTTP `/json/list` discovery preserves usable siblings when optional metadata is malformed: attachment status becomes unknown and diagnostic records appear in `limitations`. Target identity and socket authority are validated independently before selection and connection.

```mermaid
graph TD
    UserBrowser["UserOwnedBrowser"] -->|"HTTP /json/version & /json/list"| CdpEndpoint["CdpEndpoint.ts"]
    CdpBrowserProvider["CdpBrowserProvider.listTargets()"] --> discoverCdpEndpoint["discoverCdpEndpoint()"]
    discoverCdpEndpoint --> CdpEndpointDiscovery["CdpEndpointDiscovery"]
    CdpEndpointDiscovery --> CdpEndpointTarget["CdpEndpointTarget[]"]
    CdpEndpointTarget --> SanitizedTarget["Sanitized Target Title & WebSocket"]

    subgraph CodeEntitySpace
        CdpBrowserProvider
        discoverCdpEndpoint
        CdpEndpointDiscovery
        CdpEndpointTarget
    end
```
**Figure 1: Code Entity Mapping for CDP Endpoint Discovery**

Sources:
* [src/browser/CdpConnection.ts:1-20]()
* [tests/fixtures/fakeCdpBrowserTypes.ts:11-32]()

## Target Sessions and Page Capture

Once a target is identified, REA establishes a CDP session via the `CdpConnection` class [src/browser/CdpConnection.ts:46-73](). `CdpConnection` manages the WebSocket transport to the CDP endpoint, handling command serialization, timeout enforcement, and asynchronous event dispatch [src/browser/CdpConnection.ts:123-196]().

The `capturePage` function coordinates the complete inspection process:
1. Initializes a `CdpCaptureEvents` accumulator [src/browser/CdpPageCapture.ts:80-81]().
2. Attaches an event listener to `CdpConnection` to stream wire events [src/browser/CdpPageCapture.ts:82-85]().
3. Authorizes the observation window and captures JSON response bodies [src/browser/CdpPageCapture.ts:150-151]().
4. Resolves the main frame via `authorizedMainFrame` [src/browser/CdpPageCapture.ts:152-158]().
5. Invokes structural capture helpers such as `captureFrames` [src/browser/CdpPageCapture.ts:160-166](), `captureResources` [src/browser/CdpPageCapture.ts:171]() and storage capture functions [src/browser/CdpPageCapture.ts:68]().
6. Asserts capture stability against navigation or origin violations before returning a `CapturedPage` object [src/browser/CdpPageCapture.ts:111-117]().

```mermaid
graph TD
    capturePage["capturePage()"] --> CdpConnection["CdpConnection.send()"]
    CdpConnection --> authorizeObservationWindow["authorizeObservationWindow()"]
    authorizeObservationWindow --> authorizedMainFrame["authorizedMainFrame()"]
    authorizedMainFrame --> captureFrames["captureFrames()"]
    captureFrames --> captureResources["captureResources()"]
    captureResources --> captureStorage["captureStorage()"]
    captureStorage --> CapturedPage["CapturedPage Object"]

    subgraph CodeEntitySpace
        capturePage
        CdpConnection
        authorizeObservationWindow
        authorizedMainFrame
        captureFrames
        captureResources
        captureStorage
    end
```
**Figure 2: Page Capture Execution Flow and Code Mapping**

Sources:
* [src/browser/CdpConnection.ts:46-73]()
* [src/browser/CdpConnection.ts:123-196]()
* [src/browser/CdpPageCapture.ts:77-121]()
* [src/browser/CdpPageCapture.ts:145-171]()

## Capture Events and Event Accumulation

The `CdpCaptureEvents` class serves as the central event accumulator during page capture [src/browser/CdpCaptureEvents.ts:20-21](). It ingests raw CDP events and normalizes payloads into structured domains: scripts, execution context frame mappings, network requests/responses, console API calls, WebSocket frames, response metadata, and agent hints [src/browser/CdpCaptureEvents.ts:23-45]().

The `ingest` method maps incoming wire method names (such as `Runtime.executionContextCreated`, `Debugger.scriptParsed`, and network events) to specialized internal handlers, updating completeness metrics dynamically [src/browser/CdpCaptureEvents.ts:152-162](). Page network and console coverage starts independently at the first observed event from that domain or its successful enable acknowledgment [src/browser/CdpCaptureEvents.ts:106-116]().

Sources:
* [src/browser/CdpCaptureEvents.ts:20-67]()
* [src/browser/CdpCaptureEvents.ts:106-162]()

## Storage Fingerprints

Storage observation is handled via dedicated protocol commands across local storage, session storage, IndexedDB, and cache storage [tests/boundary/browser/webCaptureDiff.test.ts:45-54](). 

When storage keys are omitted or unavailable, the completeness ledger logs an explicit exclusion reason (such as `provider_unavailable` or `invalid_protocol_value`), preventing downstream tooling from inferring membership changes from truncated data [tests/boundary/browser/webCaptureDiff.test.ts:80-94]().

Sources:
* [tests/boundary/browser/webCaptureDiff.test.ts:19-54]()
* [tests/boundary/browser/webCaptureDiff.test.ts:80-108]()

## Screenshots and Viewport Capture

REA supports capturing visible-viewport PNG screenshots and comparing them locally without external services. Captured screenshot payloads and comparison features evaluate discrepancies across image buffers, validating structural layout changes while maintaining strict resource limits.

Sources:
* [tests/fixtures/fakeCdpBrowserTypes.ts:79-80]()

## WebMCP Discovery

WebMCP tool discovery leverages the experimental CDP WebMCP domain to inspect in-scope tool registrations. By listening for tool additions and removals following domain activation, REA builds a complete inventory of declarations, including `input_schema` payloads and canonical `input_schema_sha256` digests.

Registrations maintain frame-local identities via `tool_key`, tracking annotation hints such as `readOnly`, `untrustedContent`, `consequential`, and `autosubmit`. REA never exposes tool invocation methods like `WebMCP.invokeTool`.

Sources:
* [tests/fixtures/fakeCdpBrowserTypes.ts:116-126]()

## Safe Metadata Redaction

REA enforces strict data minimization by sanitizing browser URLs to remove user credentials and discarding raw response headers [src/browser/CdpSafeMetadata.ts:15-19](). Only an allowlisted set of response metadata—such as parsed `Link` headers, Content-Security-Policy (CSP) directives, and agent hints—is normalized, with sensitive nonces, hashes, and external origins systematically scrubbed [src/browser/CdpSafeMetadata.ts:23-74]().

Sources:
* [src/browser/CdpSafeMetadata.ts:15-74]()

## Capture Diffing

The `compareWebCaptures` function compares normalized observations across dimensions such as DOM structure, scripts, resources, accessibility trees, and storage fingerprints [src/domain/webCaptureDiff.ts:21-56]().

Capture diffing uses strict completeness semantics: missing or truncated evidence is marked as `unknown` rather than falsely interpreted as equivalence or removal [src/domain/webCaptureDiff.ts:44-54](). Changes in node inventories or storage keys yield a `changed` status only when both observation windows report complete inventory coverage [src/domain/webCaptureDiff.ts:84-113]().

Sources:
* [src/domain/webCaptureDiff.ts:21-56]()
* [src/domain/webCaptureDiff.ts:78-113]()

---

# Page: Scenario Capture (Playwright and Electron)

# Scenario Capture (Playwright and Electron)

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/javascript/electron-observation.md](docs/guides/javascript/electron-observation.md)
- [docs/verification/electron-ipc-listeners-2026-10-16.json](docs/verification/electron-ipc-listeners-2026-10-16.json)
- [docs/verification/electron-ipc-listeners-2026-10-16.md](docs/verification/electron-ipc-listeners-2026-10-16.md)
- [docs/verification/electron-shell-sync-2026-10-16.json](docs/verification/electron-shell-sync-2026-10-16.json)
- [docs/verification/electron-shell-sync-2026-10-16.md](docs/verification/electron-shell-sync-2026-10-16.md)
- [scripts/electron-active-hook-boundaries.cjs](scripts/electron-active-hook-boundaries.cjs)
- [scripts/electron-active-hook.cjs](scripts/electron-active-hook.cjs)
- [src/browser/BrowserScenario.test.ts](src/browser/BrowserScenario.test.ts)
- [src/browser/BrowserScenarioPartialObservation.ts](src/browser/BrowserScenarioPartialObservation.ts)
- [src/browser/BrowserScenarioSecrets.ts](src/browser/BrowserScenarioSecrets.ts)
- [src/browser/BrowserScenarioSessionPort.ts](src/browser/BrowserScenarioSessionPort.ts)
- [src/browser/CdpTargetSessionOwner.ts](src/browser/CdpTargetSessionOwner.ts)
- [src/browser/PlaywrightBrowserScenarioProvider.test.ts](src/browser/PlaywrightBrowserScenarioProvider.test.ts)
- [src/browser/PlaywrightBrowserScenarioProvider.ts](src/browser/PlaywrightBrowserScenarioProvider.ts)
- [src/browser/PlaywrightElectronActiveActions.test.ts](src/browser/PlaywrightElectronActiveActions.test.ts)
- [src/browser/PlaywrightElectronActiveActions.ts](src/browser/PlaywrightElectronActiveActions.ts)
- [src/browser/PlaywrightElectronActiveProjection.test.ts](src/browser/PlaywrightElectronActiveProjection.test.ts)
- [src/browser/PlaywrightElectronActiveProjection.ts](src/browser/PlaywrightElectronActiveProjection.ts)
- [src/browser/PlaywrightElectronActiveProvider.test.ts](src/browser/PlaywrightElectronActiveProvider.test.ts)
- [src/browser/PlaywrightElectronActiveProvider.ts](src/browser/PlaywrightElectronActiveProvider.ts)
- [src/browser/PlaywrightScenarioArtifacts.test.ts](src/browser/PlaywrightScenarioArtifacts.test.ts)
- [src/browser/PlaywrightScenarioArtifacts.ts](src/browser/PlaywrightScenarioArtifacts.ts)
- [src/browser/PlaywrightScenarioBrowser.test.ts](src/browser/PlaywrightScenarioBrowser.test.ts)
- [src/browser/PlaywrightScenarioBrowser.ts](src/browser/PlaywrightScenarioBrowser.ts)
- [src/browser/PlaywrightScenarioEvents.sharedContext.test.ts](src/browser/PlaywrightScenarioEvents.sharedContext.test.ts)
- [src/browser/PlaywrightScenarioEvents.test.ts](src/browser/PlaywrightScenarioEvents.test.ts)
- [src/browser/PlaywrightScenarioEvents.ts](src/browser/PlaywrightScenarioEvents.ts)
- [src/browser/PlaywrightScenarioSession.test.ts](src/browser/PlaywrightScenarioSession.test.ts)
- [src/browser/PlaywrightScenarioSession.ts](src/browser/PlaywrightScenarioSession.ts)
- [src/browser/PlaywrightScenarioStorage.test.ts](src/browser/PlaywrightScenarioStorage.test.ts)
- [src/browser/PlaywrightScenarioStorage.ts](src/browser/PlaywrightScenarioStorage.ts)
- [src/browser/ScenarioCommandDeadline.ts](src/browser/ScenarioCommandDeadline.ts)
- [src/domain/artifactGraph.test.ts](src/domain/artifactGraph.test.ts)
- [src/domain/browserObservationError.ts](src/domain/browserObservationError.ts)
- [src/domain/browserScenario.test.ts](src/domain/browserScenario.test.ts)
- [src/domain/browserScenario.ts](src/domain/browserScenario.ts)
- [src/domain/browserScenarioCapture.test.ts](src/domain/browserScenarioCapture.test.ts)
- [src/domain/browserScenarioCapture.ts](src/domain/browserScenarioCapture.ts)
- [src/domain/browserScenarioCaptureLimits.ts](src/domain/browserScenarioCaptureLimits.ts)
- [src/domain/browserScenarioCaptureValues.ts](src/domain/browserScenarioCaptureValues.ts)
- [src/domain/browserScenarioDiff.test.ts](src/domain/browserScenarioDiff.test.ts)
- [src/domain/browserScenarioDiff.ts](src/domain/browserScenarioDiff.ts)
- [src/domain/browserScenarioDiffEvidence.ts](src/domain/browserScenarioDiffEvidence.ts)
- [src/domain/browserScenarioDiffValues.ts](src/domain/browserScenarioDiffValues.ts)
- [src/domain/browserScenarioNetworkComparison.ts](src/domain/browserScenarioNetworkComparison.ts)
- [src/domain/browserScenarioNormalization.ts](src/domain/browserScenarioNormalization.ts)
- [src/domain/browserScenarioValues.ts](src/domain/browserScenarioValues.ts)
- [src/domain/javascript/electronActiveObservation.ts](src/domain/javascript/electronActiveObservation.ts)
- [src/domain/webCaptureDiffSchemas.ts](src/domain/webCaptureDiffSchemas.ts)
- [tests/acceptance/browser/browserScenarioLaunchFailure.test.ts](tests/acceptance/browser/browserScenarioLaunchFailure.test.ts)
- [tests/boundary/browser/cdpTargetSessionOwner.test.ts](tests/boundary/browser/cdpTargetSessionOwner.test.ts)
- [tests/boundary/browser/electronActiveHook.test.ts](tests/boundary/browser/electronActiveHook.test.ts)
- [tests/boundary/cli/browserCli.test.ts](tests/boundary/cli/browserCli.test.ts)
- [tests/boundary/mcp/browserScenarioMcp.test.ts](tests/boundary/mcp/browserScenarioMcp.test.ts)
- [tests/boundary/process/processFixtureLifecycle.test.ts](tests/boundary/process/processFixtureLifecycle.test.ts)

</details>



This page details the implementation of browser and application scenario capture within REA, focusing on the `PlaywrightBrowserScenarioProvider` [src/browser/PlaywrightBrowserScenarioProvider.ts:1-63]() and its integration with active Electron applications through `PlaywrightElectronActiveProvider` [src/browser/PlaywrightElectronActiveProvider.ts:72-84](). It covers the lifecycle of scenario sessions, event and artifact collection, the browser scenario contract, active Electron observation workflows via `scripts/electron-active-hook.cjs` [src/browser/PlaywrightElectronActiveProvider.ts:60-62](), and passive Electron inspection of `file://` renderer pages.

Sources:
- [src/browser/PlaywrightBrowserScenarioProvider.ts:1-63]()
- [src/browser/PlaywrightElectronActiveProvider.ts:60-84]()

---

## PlaywrightBrowserScenarioProvider and Session Lifecycle

The `PlaywrightBrowserScenarioProvider` [src/browser/PlaywrightBrowserScenarioProvider.ts:72-84]() executes declarative browser scenarios validated against `browserScenarioSchema` [src/domain/browserScenario.ts](). It uses Playwright to launch or connect to a browser instance, step through a defined sequence of actions, and gather structured artifacts and telemetry.

Scenario sessions are encapsulated by `PlaywrightScenarioSession` [src/browser/PlaywrightScenarioSession.ts:82-104](). The session manages launch versus connect modes, sets up execution boundaries through `withPlaywrightExecutionBoundary` [src/browser/PlaywrightScenarioSession.ts:32-34](), and coordinates cleanup retries via `PlaywrightScenarioBrowserCleanupOwner` [src/browser/PlaywrightScenarioBrowser.ts:74-92]().

```mermaid
graph TD
    "BrowserScenario"["browserScenarioSchema"] -->|"passes config"| "PlaywrightBrowserScenarioProvider"
    "PlaywrightBrowserScenarioProvider" -->|"calls open()"| "PlaywrightScenarioSession"
    "PlaywrightScenarioSession" -->|"launches browser"| "openPlaywrightScenarioBrowser"
    "openPlaywrightScenarioBrowser" -->|"returns"| "OpenedScenarioBrowser"
    "OpenedScenarioBrowser" -->|"managed by"| "PlaywrightScenarioBrowserCleanupOwner"

    style BrowserScenario fill:none,stroke:#333,stroke-width:2px;
    style PlaywrightBrowserScenarioProvider fill:none,stroke:#333,stroke-width:2px;
    style PlaywrightScenarioSession fill:none,stroke:#333,stroke-width:2px;
    style openPlaywrightScenarioBrowser fill:none,stroke:#333,stroke-width:2px;
    style OpenedScenarioBrowser fill:none,stroke:#333,stroke-width:2px;
    style PlaywrightScenarioBrowserCleanupOwner fill:none,stroke:#333,stroke-width:2px;
```
**Title: Playwright Browser Scenario Architecture and Code Entities**

Sources:
- [src/browser/PlaywrightBrowserScenarioProvider.ts:72-84]()
- [src/browser/PlaywrightScenarioSession.ts:82-104]()
- [src/browser/PlaywrightScenarioBrowser.ts:50-92]()

---

## Scenario Sessions, Events, and Artifacts

When a scenario session is initiated, `PlaywrightScenarioSession.open` resolves declared secrets via `BrowserScenarioSecrets.resolve` [src/browser/PlaywrightScenarioSession.ts:169-171]() and sets up cookies, navigation timeouts, and execution prerequisites [src/browser/PlaywrightScenarioSession.ts:55-80]().

Telemetry collection spans multiple mechanisms:
- **Events**: `PlaywrightScenarioEvents` tracks console logs, page errors, network activity, websockets, and workers, recording sequence numbers and step associations [src/browser/PlaywrightScenarioSession.ts:90]().
- **Artifacts**: `capturePlaywrightStepArtifacts` collects per-step or end-of-scenario artifacts including screenshots, DOM snapshots, accessibility trees, URLs, navigation history, and storage dumps [src/browser/PlaywrightScenarioSession.ts:26]().
- **Partial Observations**: When operations fail or are aborted, `browserScenarioCaptureData` and `browserScenarioOperationFailure` produce structured partial observations [src/browser/BrowserScenarioPartialObservation.ts:36-38]().

```mermaid
graph TD
    "PlaywrightScenarioSession" -->|"performs action"| "performPlaywrightScenarioAction"
    "PlaywrightScenarioSession" -->|"captures step"| "capturePlaywrightStepArtifacts"
    "PlaywrightScenarioSession" -->|"records telemetry"| "PlaywrightScenarioEvents"
    "PlaywrightBrowserScenarioProvider" -->|"constructs data"| "browserScenarioCaptureData"

    style PlaywrightScenarioSession fill:none,stroke:#333,stroke-width:2px;
    style performPlaywrightScenarioAction fill:none,stroke:#333,stroke-width:2px;
    style capturePlaywrightStepArtifacts fill:none,stroke:#333,stroke-width:2px;
    style PlaywrightScenarioEvents fill:none,stroke:#333,stroke-width:2px;
    style browserScenarioCaptureData fill:none,stroke:#333,stroke-width:2px;
```
**Title: Telemetry and Step Execution Data Flow**

Sources:
- [src/browser/PlaywrightScenarioSession.ts:26-90]()
- [src/browser/PlaywrightBrowserScenarioProvider.ts:1-63]()
- [src/browser/BrowserScenarioPartialObservation.ts:36-38]()

---

## Browser Scenario Contract

The browser scenario request conforms to `browserScenarioSchema` across both MCP tools and CLI interfaces. Required and optional elements comprise:
- **`browser`**: Configuration mode (`launch` with persistent profile directories and executable paths, or `connect` to an existing loopback CDP endpoint) [src/browser/PlaywrightBrowserScenarioProvider.test.ts:64-75]().
- **`start_url`**: The initial target URL for session navigation [src/browser/PlaywrightBrowserScenarioProvider.test.ts:76]().
- **`actions`**: A declarative sequence of steps supporting actions like `click`, `wait_for`, and `wait_for_timeout` with explicit timeouts [src/browser/PlaywrightBrowserScenarioProvider.test.ts:77-81]().
- **`capture`**: Selection rules for capturing intermediate or final artifacts (`screenshot`, `dom`, `accessibility`, `url`, `history`, `storage`) and event families [src/browser/PlaywrightBrowserScenarioProvider.test.ts:84-88]().
- **`secrets`**: Declared secret definitions evaluated via `BrowserScenarioSecrets` [src/browser/PlaywrightBrowserScenarioProvider.test.ts:83]().

Sources:
- [src/domain/browserScenario.ts]()
- [src/browser/PlaywrightBrowserScenarioProvider.test.ts:64-88]()

---

## Electron Active Provider and Hook

The `PlaywrightElectronActiveProvider` implements `ElectronActiveObservationPort` to launch and instrument Electron applications [src/browser/PlaywrightElectronActiveProvider.ts:72-84](). It initiates the Electron executable via Playwright's `_electron.launch` while requiring `scripts/electron-active-hook.cjs` via Node CLI arguments [src/browser/PlaywrightElectronActiveProvider.ts:60-62]().

The active hook intercepts main process startup, hooks `BrowserWindow` creation, instruments renderer preload contexts, and streams window metrics, IPC handler invocations, and timeline events back to REA [src/browser/PlaywrightElectronActiveActions.ts:33-50]() [tests/boundary/browser/electronActiveHook.test.ts:14-96]().

```mermaid
graph TD
    "CanonicalElectronActiveObservationInput" -->|"input payload"| "PlaywrightElectronActiveProvider"
    "PlaywrightElectronActiveProvider" -->|"launches with -r"| "hookPath[electron-active-hook.cjs]"
    "hookPath[electron-active-hook.cjs]" -->|"instruments"| "BrowserWindow"
    "PlaywrightElectronActiveProvider" -->|"executes actions"| "runElectronActions"
    "runElectronActions" -->|"returns result"| "ElectronActiveObservationResult"

    style CanonicalElectronActiveObservationInput fill:none,stroke:#333,stroke-width:2px;
    style PlaywrightElectronActiveProvider fill:none,stroke:#333,stroke-width:2px;
    style hookPath fill:none,stroke:#333,stroke-width:2px;
    style BrowserWindow fill:none,stroke:#333,stroke-width:2px;
    style runElectronActions fill:none,stroke:#333,stroke-width:2px;
    style ElectronActiveObservationResult fill:none,stroke:#333,stroke-width:2px;
```
**Title: Electron Active Observation Pipeline and Code Entities**

Sources:
- [src/browser/PlaywrightElectronActiveProvider.ts:60-96]()
- [src/browser/PlaywrightElectronActiveActions.ts:33-50]()
- [tests/boundary/browser/electronActiveHook.test.ts:14-96]()

---

## Electron File Scope and Passive Inspection

REA supports passive CDP inspection of running Electron/Chromium instances via `list_electron_targets` and `inspect_electron_page` without executing application code or invoking Electron APIs. 

The target boundary validates literal-port loopback HTTP endpoints and local `file://` URLs, including packaged assets residing inside `app.asar` archives. It verifies that path components map to regular archive entries before exposing DOM structures, frame metadata, script sources, and worker inventories.

Sources:
- [src/browser/PlaywrightElectronActiveProvider.ts:72-113]()
- [src/browser/PlaywrightElectronActiveActions.ts:77-186]()

---

# Page: JavaScript Static and Semantic Analysis

# JavaScript Static and Semantic Analysis

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/android/flutter-analysis.md](docs/guides/android/flutter-analysis.md)
- [docs/guides/javascript/javascript-artifact-reconstruction.md](docs/guides/javascript/javascript-artifact-reconstruction.md)
- [docs/guides/web/web-source-location.md](docs/guides/web/web-source-location.md)
- [docs/specs/analysis/recoverable-budgets/tasks.md](docs/specs/analysis/recoverable-budgets/tasks.md)
- [docs/specs/web/source-map-budget-recovery/spec.md](docs/specs/web/source-map-budget-recovery/spec.md)
- [src/application/javascript/JavaScriptArtifactGraphFindings.ts](src/application/javascript/JavaScriptArtifactGraphFindings.ts)
- [src/application/javascript/JavaScriptSemanticGraphAssignments.test.ts](src/application/javascript/JavaScriptSemanticGraphAssignments.test.ts)
- [src/application/javascript/JavaScriptSemanticGraphBuilder.test.ts](src/application/javascript/JavaScriptSemanticGraphBuilder.test.ts)
- [src/application/javascript/JavaScriptSemanticGraphBuilder.ts](src/application/javascript/JavaScriptSemanticGraphBuilder.ts)
- [src/application/javascript/JavaScriptSemanticGraphConstruction.ts](src/application/javascript/JavaScriptSemanticGraphConstruction.ts)
- [src/application/javascript/JavaScriptSemanticGraphFlowProjection.ts](src/application/javascript/JavaScriptSemanticGraphFlowProjection.ts)
- [src/application/javascript/JavaScriptSemanticGraphObjectProjection.ts](src/application/javascript/JavaScriptSemanticGraphObjectProjection.ts)
- [src/application/javascript/JavaScriptSemanticGraphProjection.ts](src/application/javascript/JavaScriptSemanticGraphProjection.ts)
- [src/application/javascript/JavaScriptSemanticGraphResources.test.ts](src/application/javascript/JavaScriptSemanticGraphResources.test.ts)
- [src/application/javascript/JavaScriptSemanticGraphScope.test.ts](src/application/javascript/JavaScriptSemanticGraphScope.test.ts)
- [src/application/javascript/JavaScriptSemanticGraphSeedQueries.test.ts](src/application/javascript/JavaScriptSemanticGraphSeedQueries.test.ts)
- [src/application/javascript/JavaScriptSemanticTraceService.ts](src/application/javascript/JavaScriptSemanticTraceService.ts)
- [src/application/javascript/JavaScriptSemanticUnknownCapacity.test.ts](src/application/javascript/JavaScriptSemanticUnknownCapacity.test.ts)
- [src/browser/CdpCaptureEvents.redirectBodyShape.test.ts](src/browser/CdpCaptureEvents.redirectBodyShape.test.ts)
- [src/browser/WebBundleAnalysisWorker.test.ts](src/browser/WebBundleAnalysisWorker.test.ts)
- [src/browser/WebBundleAnalysisWorker.ts](src/browser/WebBundleAnalysisWorker.ts)
- [src/browser/WebBundleAnalysisWorkerReadCompletion.test.ts](src/browser/WebBundleAnalysisWorkerReadCompletion.test.ts)
- [src/domain/compactStringIdentity.ts](src/domain/compactStringIdentity.ts)
- [src/domain/javascript/electronStaticAnalysisBrowser.ts](src/domain/javascript/electronStaticAnalysisBrowser.ts)
- [src/domain/javascript/electronStaticAnalysisIdentity.test.ts](src/domain/javascript/electronStaticAnalysisIdentity.test.ts)
- [src/domain/javascript/electronStaticAnalysisIpc.ts](src/domain/javascript/electronStaticAnalysisIpc.ts)
- [src/domain/javascript/electronStaticAnalysisOptions.test.ts](src/domain/javascript/electronStaticAnalysisOptions.test.ts)
- [src/domain/javascript/electronStaticAnalysisValues.ts](src/domain/javascript/electronStaticAnalysisValues.ts)
- [src/domain/javascript/javascriptApplicationProjectionResources.ts](src/domain/javascript/javascriptApplicationProjectionResources.ts)
- [src/domain/javascript/javascriptAstValues.test.ts](src/domain/javascript/javascriptAstValues.test.ts)
- [src/domain/javascript/javascriptAstValues.ts](src/domain/javascript/javascriptAstValues.ts)
- [src/domain/javascript/javascriptCommonJsAssignAppPath.test.ts](src/domain/javascript/javascriptCommonJsAssignAppPath.test.ts)
- [src/domain/javascript/javascriptCommonJsExportReceivers.ts](src/domain/javascript/javascriptCommonJsExportReceivers.ts)
- [src/domain/javascript/javascriptElectronAppPathChanges.ts](src/domain/javascript/javascriptElectronAppPathChanges.ts)
- [src/domain/javascript/javascriptElectronMemberWrites.ts](src/domain/javascript/javascriptElectronMemberWrites.ts)
- [src/domain/javascript/javascriptGraphqlOperations.ts](src/domain/javascript/javascriptGraphqlOperations.ts)
- [src/domain/javascript/javascriptMemberMutationCoverage.test.ts](src/domain/javascript/javascriptMemberMutationCoverage.test.ts)
- [src/domain/javascript/javascriptModuleDeclaration.ts](src/domain/javascript/javascriptModuleDeclaration.ts)
- [src/domain/javascript/javascriptRpcEndpoints.test.ts](src/domain/javascript/javascriptRpcEndpoints.test.ts)
- [src/domain/javascript/javascriptRpcEndpoints.ts](src/domain/javascript/javascriptRpcEndpoints.ts)
- [src/domain/javascript/javascriptSemanticAmbientWrites.test.ts](src/domain/javascript/javascriptSemanticAmbientWrites.test.ts)
- [src/domain/javascript/javascriptSemanticAmbientWrites.ts](src/domain/javascript/javascriptSemanticAmbientWrites.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.export_lifetimes.test.ts](src/domain/javascript/javascriptSemanticAnalysis.export_lifetimes.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.provenance_limits.test.ts](src/domain/javascript/javascriptSemanticAnalysis.provenance_limits.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.reference_lifetimes.test.ts](src/domain/javascript/javascriptSemanticAnalysis.reference_lifetimes.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.require_links.test.ts](src/domain/javascript/javascriptSemanticAnalysis.require_links.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.scope_depth.test.ts](src/domain/javascript/javascriptSemanticAnalysis.scope_depth.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.structure.test.ts](src/domain/javascript/javascriptSemanticAnalysis.structure.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.ts](src/domain/javascript/javascriptSemanticAnalysis.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.typed_array_references.test.ts](src/domain/javascript/javascriptSemanticAnalysis.typed_array_references.test.ts)
- [src/domain/javascript/javascriptSemanticAnalysis.unions.test.ts](src/domain/javascript/javascriptSemanticAnalysis.unions.test.ts)
- [src/domain/javascript/javascriptSemanticCallResolution.test.ts](src/domain/javascript/javascriptSemanticCallResolution.test.ts)
- [src/domain/javascript/javascriptSemanticCallResolution.ts](src/domain/javascript/javascriptSemanticCallResolution.ts)
- [src/domain/javascript/javascriptSemanticChildProcesses.test.ts](src/domain/javascript/javascriptSemanticChildProcesses.test.ts)
- [src/domain/javascript/javascriptSemanticDerivedAnalysis.ts](src/domain/javascript/javascriptSemanticDerivedAnalysis.ts)
- [src/domain/javascript/javascriptSemanticGraph.ts](src/domain/javascript/javascriptSemanticGraph.ts)
- [src/domain/javascript/javascriptSemanticGraphQuery.test.ts](src/domain/javascript/javascriptSemanticGraphQuery.test.ts)
- [src/domain/javascript/javascriptSemanticGraphTraversal.test.ts](src/domain/javascript/javascriptSemanticGraphTraversal.test.ts)
- [src/domain/javascript/javascriptSemanticIr.ts](src/domain/javascript/javascriptSemanticIr.ts)
- [src/domain/javascript/javascriptSemanticMemberMutations.ts](src/domain/javascript/javascriptSemanticMemberMutations.ts)
- [src/domain/javascript/javascriptSemanticMutationInitializers.test.ts](src/domain/javascript/javascriptSemanticMutationInitializers.test.ts)
- [src/domain/javascript/javascriptSemanticMutationInitializers.ts](src/domain/javascript/javascriptSemanticMutationInitializers.ts)
- [src/domain/javascript/javascriptSemanticProjection.ts](src/domain/javascript/javascriptSemanticProjection.ts)
- [src/domain/javascript/javascriptSemanticPropertyPaths.test.ts](src/domain/javascript/javascriptSemanticPropertyPaths.test.ts)
- [src/domain/javascript/javascriptSemanticPropertyPaths.ts](src/domain/javascript/javascriptSemanticPropertyPaths.ts)
- [src/domain/javascript/javascriptSemanticQuery.ts](src/domain/javascript/javascriptSemanticQuery.ts)
- [src/domain/javascript/javascriptSemanticQueryIdentity.ts](src/domain/javascript/javascriptSemanticQueryIdentity.ts)
- [src/domain/javascript/javascriptSemanticQuerySchemas.ts](src/domain/javascript/javascriptSemanticQuerySchemas.ts)
- [src/domain/javascript/javascriptSemanticReturnedReferences.ts](src/domain/javascript/javascriptSemanticReturnedReferences.ts)
- [src/domain/javascript/javascriptSemanticReturns.ts](src/domain/javascript/javascriptSemanticReturns.ts)
- [src/domain/javascript/javascriptSemanticState.ts](src/domain/javascript/javascriptSemanticState.ts)
- [src/domain/javascript/javascriptSemanticTypedArrays.ts](src/domain/javascript/javascriptSemanticTypedArrays.ts)
- [src/domain/javascript/javascriptSemanticValues.ts](src/domain/javascript/javascriptSemanticValues.ts)
- [src/domain/javascript/javascriptStaticAnalysis.mapEndpoints.test.ts](src/domain/javascript/javascriptStaticAnalysis.mapEndpoints.test.ts)
- [src/domain/javascript/javascriptStaticAnalysis.ts](src/domain/javascript/javascriptStaticAnalysis.ts)
- [src/domain/javascript/javascriptStaticAnalysisCalleeBoundary.test.ts](src/domain/javascript/javascriptStaticAnalysisCalleeBoundary.test.ts)
- [src/domain/javascript/javascriptStaticAnalysisCalls.ts](src/domain/javascript/javascriptStaticAnalysisCalls.ts)
- [src/domain/javascript/javascriptStaticAnalysisHelpers.ts](src/domain/javascript/javascriptStaticAnalysisHelpers.ts)
- [src/domain/javascript/javascriptStaticAnalysisState.ts](src/domain/javascript/javascriptStaticAnalysisState.ts)
- [src/domain/javascript/javascriptStaticAnalysisTypes.ts](src/domain/javascript/javascriptStaticAnalysisTypes.ts)
- [src/domain/javascript/javascriptStaticApiIdentity.test.ts](src/domain/javascript/javascriptStaticApiIdentity.test.ts)
- [src/domain/javascript/javascriptStaticPathIntrinsics.ts](src/domain/javascript/javascriptStaticPathIntrinsics.ts)
- [src/domain/javascript/javascriptStaticPathResolution.test.ts](src/domain/javascript/javascriptStaticPathResolution.test.ts)
- [src/domain/webBundleAnalyzer.test.ts](src/domain/webBundleAnalyzer.test.ts)
- [src/domain/webBundleAnalyzerAst.ts](src/domain/webBundleAnalyzerAst.ts)
- [src/domain/webBundleAnalyzerInspection.ts](src/domain/webBundleAnalyzerInspection.ts)
- [src/domain/webBundleAnalyzerResult.ts](src/domain/webBundleAnalyzerResult.ts)
- [src/domain/webModuleImports.test.ts](src/domain/webModuleImports.test.ts)
- [src/domain/webModuleImports.ts](src/domain/webModuleImports.ts)
- [src/javascript/analysis/JavaScriptAnalysisWorker.ts](src/javascript/analysis/JavaScriptAnalysisWorker.ts)
- [src/javascript/analysis/JavaScriptAnalysisWorkerProtocol.ts](src/javascript/analysis/JavaScriptAnalysisWorkerProtocol.ts)
- [src/javascript/analysis/JavaScriptAnalysisWorkerSchemas.ts](src/javascript/analysis/JavaScriptAnalysisWorkerSchemas.ts)
- [src/javascript/analysis/JavaScriptAnalysisWorkerServer.ts](src/javascript/analysis/JavaScriptAnalysisWorkerServer.ts)
- [src/process/OwnedWorkerRuntime.test.ts](src/process/OwnedWorkerRuntime.test.ts)
- [src/process/OwnedWorkerRuntime.ts](src/process/OwnedWorkerRuntime.ts)
- [tests/acceptance/applications/electronPreloadOverridesCli.test.ts](tests/acceptance/applications/electronPreloadOverridesCli.test.ts)
- [tests/acceptance/applications/exportedFunctionBindingsCli.test.ts](tests/acceptance/applications/exportedFunctionBindingsCli.test.ts)
- [tests/acceptance/applications/javascriptCheckpointReserveCli.test.ts](tests/acceptance/applications/javascriptCheckpointReserveCli.test.ts)
- [tests/acceptance/applications/javascriptChildHandleOwnership.test.ts](tests/acceptance/applications/javascriptChildHandleOwnership.test.ts)
- [tests/acceptance/applications/javascriptEventPayload.test.ts](tests/acceptance/applications/javascriptEventPayload.test.ts)
- [tests/acceptance/applications/javascriptReturnedAppPathChanges.test.ts](tests/acceptance/applications/javascriptReturnedAppPathChanges.test.ts)
- [tests/acceptance/applications/javascriptRpcPropertyOwnershipCli.test.ts](tests/acceptance/applications/javascriptRpcPropertyOwnershipCli.test.ts)
- [tests/acceptance/applications/javascriptStaticApiIdentity.test.ts](tests/acceptance/applications/javascriptStaticApiIdentity.test.ts)
- [tests/acceptance/applications/javascriptWorkerUrlCli.test.ts](tests/acceptance/applications/javascriptWorkerUrlCli.test.ts)
- [tests/acceptance/applications/withMemberMutationCli.test.ts](tests/acceptance/applications/withMemberMutationCli.test.ts)
- [tests/acceptance/browser/webBundleSchemaCoverageCliMcp.test.ts](tests/acceptance/browser/webBundleSchemaCoverageCliMcp.test.ts)
- [tests/boundary/browser/webWorkerFinalizationCancellation.test.ts](tests/boundary/browser/webWorkerFinalizationCancellation.test.ts)
- [tests/boundary/cli/javascriptLogicalChainScaling.test.ts](tests/boundary/cli/javascriptLogicalChainScaling.test.ts)
- [tests/boundary/filesystem/javascript-applications/javascriptApplicationSignedZero.test.ts](tests/boundary/filesystem/javascript-applications/javascriptApplicationSignedZero.test.ts)
- [tests/boundary/javascript/graphqlOperationGrammar.test.ts](tests/boundary/javascript/graphqlOperationGrammar.test.ts)
- [tests/boundary/javascript/javascriptApplicationProjectionEstimate.test.ts](tests/boundary/javascript/javascriptApplicationProjectionEstimate.test.ts)
- [tests/boundary/javascript/javascriptApplicationProjectionSharedBudget.test.ts](tests/boundary/javascript/javascriptApplicationProjectionSharedBudget.test.ts)
- [tests/boundary/javascript/javascriptParentResultAdmission.test.ts](tests/boundary/javascript/javascriptParentResultAdmission.test.ts)
- [tests/boundary/javascript/javascriptSourceAnalysisWorker.test.ts](tests/boundary/javascript/javascriptSourceAnalysisWorker.test.ts)
- [tests/boundary/javascript/javascriptStaticProjectionReclamation.test.ts](tests/boundary/javascript/javascriptStaticProjectionReclamation.test.ts)
- [tests/boundary/javascript/javascriptWorkerFinalizationCancellation.test.ts](tests/boundary/javascript/javascriptWorkerFinalizationCancellation.test.ts)
- [tests/boundary/javascript/workerFailureComposition.test.ts](tests/boundary/javascript/workerFailureComposition.test.ts)
- [tests/boundary/javascript/workerOrderAudit.test.ts](tests/boundary/javascript/workerOrderAudit.test.ts)
- [tests/boundary/javascriptSemanticTraceEvidence.test.ts](tests/boundary/javascriptSemanticTraceEvidence.test.ts)
- [tests/boundary/mcp/retainedApplicationEvidenceMcp.test.ts](tests/boundary/mcp/retainedApplicationEvidenceMcp.test.ts)
- [tests/boundary/mcp/serverLifecycleMcp.test.ts](tests/boundary/mcp/serverLifecycleMcp.test.ts)
- [tests/fixtures/javascriptSemanticGraph.ts](tests/fixtures/javascriptSemanticGraph.ts)
- [tests/fixtures/javascriptWorkerCheckpoint.ts](tests/fixtures/javascriptWorkerCheckpoint.ts)
- [tests/process-global/cliSelectedEnvironment.test.ts](tests/process-global/cliSelectedEnvironment.test.ts)
- [tests/support/javascriptSemanticGraphFixture.ts](tests/support/javascriptSemanticGraphFixture.ts)

</details>



This page covers REA's JavaScript static and semantic analysis engine, which handles web bundle AST inspection, module resolution, semantic Intermediate Representation (IR) generation (scopes, bindings, calls, dataflow, and property mutations), AST fingerprinting, bundler adaptation, source map tracing and recovery via `fetchWebSourceMaps`, and multi-process worker isolation via `JavaScriptAnalysisWorker`.

## Web Bundle Analyzer AST Inspection

The web bundle analyzer extracts and evaluates scripts from web pages or archived distributions without executing untrusted code [docs/javascript-artifact-reconstruction.md:3-3](). Parsing raw source text into an Abstract Syntax Tree (AST) is performed by `parseJavaScriptSource`, and inspection routines traverse the tree using Babel types to locate endpoints, storage operations, and module dependencies [src/domain/javascript/javascriptSourceParser.ts:111-113](). Parse failures are isolated per script so that a syntax error in one module does not abort the entire bundle analysis pipeline [src/domain/webBundleAnalyzer.test.ts:57-97]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_BUNDLE["Web Bundle / ASAR Archive"] --> NL_SCRIPT["Captured Script Content"]
        NL_SCRIPT --> NL_AST["Abstract Syntax Tree (AST)"]
    end
    subgraph "Code Entity Space"
        NL_BUNDLE --> CE_ANALYZE["analyzeCapturedWebBundle"]
        CE_ANALYZE --> CE_SCRIPT["analyzeCapturedWebScript"]
        CE_SCRIPT --> CE_PARSE["parseJavaScriptSource"]
        CE_PARSE --> CE_STATIC["analyzeJavaScriptStaticSource"]
        CE_STATIC --> CE_TRAVERSE["traverseStaticSourceSteps"]
        CE_TRAVERSE --> CE_CALL["inspectCall"]
    end

    style NL_BUNDLE fill:none,stroke:#333,stroke-width:2px
    style NL_SCRIPT fill:none,stroke:#333,stroke-width:2px
    style NL_AST fill:none,stroke:#333,stroke-width:2px
    style CE_ANALYZE fill:none,stroke:#333,stroke-width:2px
    style CE_SCRIPT fill:none,stroke:#333,stroke-width:2px
    style CE_PARSE fill:none,stroke:#333,stroke-width:2px
    style CE_STATIC fill:none,stroke:#333,stroke-width:2px
    style CE_TRAVERSE fill:none,stroke:#333,stroke-width:2px
    style CE_CALL fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Web Bundle AST Inspection Pipeline**

Sources:
* [docs/javascript-artifact-reconstruction.md:3-3]()
* [src/domain/webBundleAnalyzer.test.ts:57-97]()
* [src/domain/javascript/javascriptSourceParser.ts:111-113]()

## Module Imports and Path Resolution

Module dependencies are established by resolving import specifiers across multiple contexts (`package-entrypoint`, `filesystem-expression`, `module-specifier`, `html-reference`, `url-reference`) [src/application/javascript/JavaScriptArtifactPathResolution.ts:40-45](). 

Path resolution logic classifies specifiers and queries the artifact inventory without executing host filesystem access:
* **Static and Dynamic Imports**: Captured via `analyzeJavaScriptStaticSource` and mapped to artifact files [src/domain/javascript/javascriptSemanticProjection.ts:93-125]() [src/domain/javascript/javascriptStaticAnalysisCalls.ts:97-103]().
* **CommonJS `require`**: Resolved through `resolveArtifactPathByContext` utilizing package import aliases and relative path rules [src/application/javascript/JavaScriptArtifactPathResolution.ts:85-107]() [src/domain/javascript/javascriptSemanticProjection.ts:143-150]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["resolveArtifactPathByContext"] --> B["classifyPackageImportSpecifier"]
        A --> C["lookupExactPackageImport"]
        A --> D["isRelativeJavaScriptModuleSpecifier"]
        B --> E["ArtifactPathResolution"]
        C --> E
        D --> E
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Module Path Resolution Workflow**

Sources:
* [src/application/javascript/JavaScriptArtifactPathResolution.ts:40-45]()
* [src/application/javascript/JavaScriptArtifactPathResolution.ts:85-107]()
* [src/domain/javascript/javascriptSemanticProjection.ts:93-150]()
* [src/domain/javascript/javascriptStaticAnalysisCalls.ts:97-103]()

## JavaScript Semantic IR (Scopes, Bindings, Calls, Dataflow, and Mutations)

REA constructs a semantic Intermediate Representation (IR) to track scopes, variable bindings, call graphs, dataflow, and side effects [src/domain/javascript/javascriptSemanticAnalysis.ts:175-182]().

### Scopes and State Structures
Lexical scopes, variable bindings, and initializers are maintained using mutable state containers (`JavaScriptSemanticBindingState`, `JavaScriptSemanticScopeState`, `JavaScriptSemanticAnalysisState`) during AST traversal [src/domain/javascript/javascriptSemanticAnalysis.ts:41-46](). Entry points like `analyzeJavaScriptSemantics` parse source files and execute semantic reconstruction [src/domain/javascript/javascriptSemanticAnalysis.ts:175-182]().

### Mutation and Dataflow Tracking
Property modifications and assignment operations are indexed via `collectSemanticMemberMutationsSteps` [src/domain/javascript/javascriptSemanticMemberMutations.ts:71-71](). This tracks explicit property writes, compound updates, object spreading, destructuring aliases, and prototype shadowing. Value evaluation caches are managed via `clearSemanticValueCaches` to ensure cache consistency when side effects mutate tracked memory locations [src/domain/javascript/javascriptSemanticValues.ts:194-196]().

Sources:
* [src/domain/javascript/javascriptSemanticAnalysis.ts:41-46]()
* [src/domain/javascript/javascriptSemanticAnalysis.ts:175-182]()
* [src/domain/javascript/javascriptSemanticMemberMutations.ts:71-71]()
* [src/domain/javascript/javascriptSemanticValues.ts:194-196]()

## AST Fingerprints and Bundler Adapters

AST fingerprinting generates structural, rename-resistant hashes of code segments. REA features bundler-specific adapters that decompose monolithic bundles generated by Webpack, Vite, and Esbuild. Helpers such as `chunkRuntime` and `moduleFactory` identify wrapper structures, module tables, entry points, and asynchronous chunk loaders [src/domain/javascript/javascriptStaticAnalysisHelpers.ts:73-86] [src/domain/javascript/javascriptStaticAnalysisHelpers.ts:124-139]().

Sources:
* [src/domain/javascript/javascriptStaticAnalysisHelpers.ts:73-86]()
* [src/domain/javascript/javascriptStaticAnalysisHelpers.ts:124-139]()

## Source Map Tracing and Recovery

Source map acquisition and decoding are managed by `fetchWebSourceMaps` [src/browser/WebSourceMapFetcher.ts:100-105](). The subsystem enforces strict network timeout limits (defaulting to 30 seconds via `selectedBrowserDeadlineMs`), enforces a 64 MiB response budget (`SOURCE_MAP_RESPONSE_BYTES`), and validates source map JSON envelopes against formatting rules [src/browser/WebSourceMapFetcher.ts:40-43]() [src/browser/WebSourceMapFetcher.ts:72-74]().

```mermaid
graph TD
    subgraph "Code Entity Space"
        A["fetchWebSourceMaps"] --> B["selectedBrowserDeadlineMs"]
        A --> C["decodeValidatedSourceMapLeaves"]
        C --> D["inspectSourceMapValue"]
        D --> E["WebSourceMaps"]
    end

    style A fill:none,stroke:#333,stroke-width:2px
    style B fill:none,stroke:#333,stroke-width:2px
    style C fill:none,stroke:#333,stroke-width:2px
    style D fill:none,stroke:#333,stroke-width:2px
    style E fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Source Map Fetching and Decoding Pipeline**

Sources:
* [src/browser/WebSourceMapFetcher.ts:40-43]()
* [src/browser/WebSourceMapFetcher.ts:72-74]()
* [src/browser/WebSourceMapFetcher.ts:100-105]()

## Analysis Worker Isolation

Resource-intensive static analyses run inside isolated worker processes to prevent out-of-memory errors from crashing the main MCP server or CLI process. The `JavaScriptAnalysisWorker` class coordinates job execution over an owned worker runtime [src/javascript/analysis/JavaScriptAnalysisWorker.ts:114-128]() [src/process/OwnedWorkerRuntime.ts:48-52](). It monitors stdout chunk streams, enforces V8 heap thresholds, manages control-frame budgets, and handles primary failure recovery [src/javascript/analysis/JavaScriptAnalysisWorker.ts:146-164]().

```mermaid
graph TD
    subgraph "Natural Language Space"
        NL_REQ["Analysis Request"] --> NL_WORKER["Isolated Worker Spawn"]
        NL_WORKER --> NL_HEAP["V8 Heap Limit Enforcement"]
        NL_HEAP --> NL_RES["Structured Result Transfer"]
    end
    subgraph "Code Entity Space"
        NL_REQ --> CE_WORKER["JavaScriptAnalysisWorker"]
        CE_WORKER --> CE_RUNTIME["OwnedWorkerRuntime"]
        CE_RUNTIME --> CE_SPAWN["spawnOwnedProviderProcess"]
        CE_SPAWN --> CE_STDOUT["#onStdout"]
        CE_STDOUT --> CE_TRANSFER["readJavaScriptAnalysisTransfer"]
    end

    style NL_REQ fill:none,stroke:#333,stroke-width:2px
    style NL_WORKER fill:none,stroke:#333,stroke-width:2px
    style NL_HEAP fill:none,stroke:#333,stroke-width:2px
    style NL_RES fill:none,stroke:#333,stroke-width:2px
    style CE_WORKER fill:none,stroke:#333,stroke-width:2px
    style CE_RUNTIME fill:none,stroke:#333,stroke-width:2px
    style CE_SPAWN fill:none,stroke:#333,stroke-width:2px
    style CE_STDOUT fill:none,stroke:#333,stroke-width:2px
    style CE_TRANSFER fill:none,stroke:#333,stroke-width:2px
```
**Diagram: Analysis Worker Isolation Architecture**

Sources:
* [src/javascript/analysis/JavaScriptAnalysisWorker.ts:114-128]()
* [src/javascript/analysis/JavaScriptAnalysisWorker.ts:146-164]()
* [src/process/OwnedWorkerRuntime.ts:48-52]()

---

# Page: Application Workflows and Version Comparison

# Application Workflows and Version Comparison

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/ReferenceSourceGitDirectory.ts](src/application/ReferenceSourceGitDirectory.ts)
- [src/application/ReferenceSourceImport.ts](src/application/ReferenceSourceImport.ts)
- [src/application/ReferenceSourceImportEntries.test.ts](src/application/ReferenceSourceImportEntries.test.ts)
- [src/application/ReferenceSourceImportEntries.ts](src/application/ReferenceSourceImportEntries.ts)
- [src/application/ReferenceSourceImportPolicy.ts](src/application/ReferenceSourceImportPolicy.ts)
- [src/application/ReferenceSourceImportTypes.test.ts](src/application/ReferenceSourceImportTypes.test.ts)
- [src/application/ReferenceSourceImportTypes.ts](src/application/ReferenceSourceImportTypes.ts)
- [src/application/ReferenceSourceVcsAdapter.ts](src/application/ReferenceSourceVcsAdapter.ts)
- [src/application/javascript/ElectronBoundaryAnalysis.ts](src/application/javascript/ElectronBoundaryAnalysis.ts)
- [src/application/javascript/ElectronBoundaryGraph.ts](src/application/javascript/ElectronBoundaryGraph.ts)
- [src/application/javascript/ElectronBoundaryGraphCallPaths.ts](src/application/javascript/ElectronBoundaryGraphCallPaths.ts)
- [src/application/javascript/ElectronBoundaryGraphContext.ts](src/application/javascript/ElectronBoundaryGraphContext.ts)
- [src/application/javascript/ElectronBoundaryGraphIpc.ts](src/application/javascript/ElectronBoundaryGraphIpc.ts)
- [src/application/javascript/ElectronBoundaryGraphNative.ts](src/application/javascript/ElectronBoundaryGraphNative.ts)
- [src/application/javascript/ElectronBoundaryGraphWindows.ts](src/application/javascript/ElectronBoundaryGraphWindows.ts)
- [src/application/javascript/JavaScriptAnalysisControl.test.ts](src/application/javascript/JavaScriptAnalysisControl.test.ts)
- [src/application/javascript/JavaScriptAnalysisControl.ts](src/application/javascript/JavaScriptAnalysisControl.ts)
- [src/application/javascript/JavaScriptApplicationEvidence.ts](src/application/javascript/JavaScriptApplicationEvidence.ts)
- [src/application/javascript/JavaScriptApplicationEvidenceGraph.ts](src/application/javascript/JavaScriptApplicationEvidenceGraph.ts)
- [src/application/javascript/JavaScriptApplicationService.ts](src/application/javascript/JavaScriptApplicationService.ts)
- [src/application/javascript/JavaScriptApplicationWorkflowService.ts](src/application/javascript/JavaScriptApplicationWorkflowService.ts)
- [src/application/javascript/JavaScriptArtifactAnalysis.order.test.ts](src/application/javascript/JavaScriptArtifactAnalysis.order.test.ts)
- [src/application/javascript/JavaScriptArtifactAnalysis.packageMain.test.ts](src/application/javascript/JavaScriptArtifactAnalysis.packageMain.test.ts)
- [src/application/javascript/JavaScriptArtifactAnalysis.packageType.test.ts](src/application/javascript/JavaScriptArtifactAnalysis.packageType.test.ts)
- [src/application/javascript/JavaScriptArtifactGraphBuilder.ts](src/application/javascript/JavaScriptArtifactGraphBuilder.ts)
- [src/application/javascript/JavaScriptArtifactGraphBundlers.ts](src/application/javascript/JavaScriptArtifactGraphBundlers.ts)
- [src/application/javascript/JavaScriptArtifactGraphContext.ts](src/application/javascript/JavaScriptArtifactGraphContext.ts)
- [src/application/javascript/JavaScriptArtifactGraphDocuments.ts](src/application/javascript/JavaScriptArtifactGraphDocuments.ts)
- [src/application/javascript/JavaScriptArtifactGraphElectronCoverage.test.ts](src/application/javascript/JavaScriptArtifactGraphElectronCoverage.test.ts)
- [src/application/javascript/JavaScriptArtifactGraphStructure.test.ts](src/application/javascript/JavaScriptArtifactGraphStructure.test.ts)
- [src/application/javascript/JavaScriptArtifactGraphStructure.ts](src/application/javascript/JavaScriptArtifactGraphStructure.ts)
- [src/application/javascript/JavaScriptArtifactPathResolution.test.ts](src/application/javascript/JavaScriptArtifactPathResolution.test.ts)
- [src/application/javascript/JavaScriptArtifactPathResolution.ts](src/application/javascript/JavaScriptArtifactPathResolution.ts)
- [src/application/javascript/JavaScriptArtifactReconstruction.ts](src/application/javascript/JavaScriptArtifactReconstruction.ts)
- [src/application/javascript/JavaScriptHtmlBaseResolution.test.ts](src/application/javascript/JavaScriptHtmlBaseResolution.test.ts)
- [src/application/javascript/JavaScriptJsonDocuments.test.ts](src/application/javascript/JavaScriptJsonDocuments.test.ts)
- [src/application/javascript/JavaScriptJsonDocuments.ts](src/application/javascript/JavaScriptJsonDocuments.ts)
- [src/application/javascript/JavaScriptModuleRelationships.ts](src/application/javascript/JavaScriptModuleRelationships.ts)
- [src/application/javascript/JavaScriptPreloadDiscovery.ts](src/application/javascript/JavaScriptPreloadDiscovery.ts)
- [src/application/javascript/JavaScriptWrappedCallPathCancellation.test.ts](src/application/javascript/JavaScriptWrappedCallPathCancellation.test.ts)
- [src/artifacts/ArtifactResourceScope.test.ts](src/artifacts/ArtifactResourceScope.test.ts)
- [src/artifacts/ArtifactResourceScope.ts](src/artifacts/ArtifactResourceScope.ts)
- [src/contracts/javascript/javascriptExportShapeComparisonExample.ts](src/contracts/javascript/javascriptExportShapeComparisonExample.ts)
- [src/contracts/javascript/javascriptRuntimeReconciliationExample.ts](src/contracts/javascript/javascriptRuntimeReconciliationExample.ts)
- [src/domain/artifactPathSyntax.test.ts](src/domain/artifactPathSyntax.test.ts)
- [src/domain/artifactPathSyntax.ts](src/domain/artifactPathSyntax.ts)
- [src/domain/evidenceLegacy.fixture.ts](src/domain/evidenceLegacy.fixture.ts)
- [src/domain/javascript/electronCallPathBlockPrefixes.test.ts](src/domain/javascript/electronCallPathBlockPrefixes.test.ts)
- [src/domain/javascript/electronCallPathBlockPrefixes.ts](src/domain/javascript/electronCallPathBlockPrefixes.ts)
- [src/domain/javascript/electronStaticAnalysisScopedIpc.test.ts](src/domain/javascript/electronStaticAnalysisScopedIpc.test.ts)
- [src/domain/javascript/electronStaticAnalysisTypes.ts](src/domain/javascript/electronStaticAnalysisTypes.ts)
- [src/domain/javascript/electronStaticRenderer.ts](src/domain/javascript/electronStaticRenderer.ts)
- [src/domain/javascript/electronWindowConstructorSurfaces.ts](src/domain/javascript/electronWindowConstructorSurfaces.ts)
- [src/domain/javascript/electronWrappedCallPaths.test.ts](src/domain/javascript/electronWrappedCallPaths.test.ts)
- [src/domain/javascript/electronWrappedCallPaths.ts](src/domain/javascript/electronWrappedCallPaths.ts)
- [src/domain/javascript/htmlArtifactReferences.test.ts](src/domain/javascript/htmlArtifactReferences.test.ts)
- [src/domain/javascript/htmlArtifactReferences.ts](src/domain/javascript/htmlArtifactReferences.ts)
- [src/domain/javascript/javascriptApplicationAnalysis.ts](src/domain/javascript/javascriptApplicationAnalysis.ts)
- [src/domain/javascript/javascriptApplicationAnalysisSteps.test.ts](src/domain/javascript/javascriptApplicationAnalysisSteps.test.ts)
- [src/domain/javascript/javascriptArtifactFiles.ts](src/domain/javascript/javascriptArtifactFiles.ts)
- [src/domain/javascript/javascriptExportShapeComparison.ts](src/domain/javascript/javascriptExportShapeComparison.ts)
- [src/domain/javascript/javascriptExportShapeVariants.ts](src/domain/javascript/javascriptExportShapeVariants.ts)
- [src/domain/javascript/javascriptModuleResolutionMode.ts](src/domain/javascript/javascriptModuleResolutionMode.ts)
- [src/domain/javascript/javascriptPackageImportAliases.test.ts](src/domain/javascript/javascriptPackageImportAliases.test.ts)
- [src/domain/javascript/javascriptPackageImportAliases.ts](src/domain/javascript/javascriptPackageImportAliases.ts)
- [src/domain/javascript/javascriptSemanticRequireCaptures.test.ts](src/domain/javascript/javascriptSemanticRequireCaptures.test.ts)
- [src/domain/javascript/javascriptSemanticRequireOrigin.ts](src/domain/javascript/javascriptSemanticRequireOrigin.ts)
- [src/domain/javascript/javascriptSourceAnalysis.ts](src/domain/javascript/javascriptSourceAnalysis.ts)
- [src/domain/javascript/javascriptStaticAnalysisLoaderInvocations.test.ts](src/domain/javascript/javascriptStaticAnalysisLoaderInvocations.test.ts)
- [src/domain/javascript/javascriptSymbolicBindings.test.ts](src/domain/javascript/javascriptSymbolicBindings.test.ts)
- [src/domain/javascript/javascriptSymbolicBindings.ts](src/domain/javascript/javascriptSymbolicBindings.ts)
- [src/domain/javascript/javascriptSymbolicControlFlow.ts](src/domain/javascript/javascriptSymbolicControlFlow.ts)
- [src/domain/javascript/javascriptSymbolicValues.ts](src/domain/javascript/javascriptSymbolicValues.ts)
- [src/domain/referenceSourceClassification.ts](src/domain/referenceSourceClassification.ts)
- [src/domain/referenceSourceGraph.test.ts](src/domain/referenceSourceGraph.test.ts)
- [src/domain/referenceSourceGraph.ts](src/domain/referenceSourceGraph.ts)
- [src/domain/referenceSourceImportParsing.ts](src/domain/referenceSourceImportParsing.ts)
- [src/domain/referenceSourcePathIdentity.test.ts](src/domain/referenceSourcePathIdentity.test.ts)
- [src/domain/referenceSourcePathIdentity.ts](src/domain/referenceSourcePathIdentity.ts)
- [src/domain/referenceSourcePolicy.ts](src/domain/referenceSourcePolicy.ts)
- [src/domain/referenceSourceRequireBindings.ts](src/domain/referenceSourceRequireBindings.ts)
- [src/domain/referenceSourceSummary.test.ts](src/domain/referenceSourceSummary.test.ts)
- [src/domain/referenceSourceSummary.ts](src/domain/referenceSourceSummary.ts)
- [src/filesystem/OwnedDirectoryHandle.ts](src/filesystem/OwnedDirectoryHandle.ts)
- [src/reference/ReferenceSourceReader.ts](src/reference/ReferenceSourceReader.ts)
- [src/reference/ReferenceSourceReaderEntries.ts](src/reference/ReferenceSourceReaderEntries.ts)
- [src/reference/ReferenceSourceReaderErrors.ts](src/reference/ReferenceSourceReaderErrors.ts)
- [src/reference/ReferenceSourceReaderFile.ts](src/reference/ReferenceSourceReaderFile.ts)
- [src/reference/ReferenceSourceReaderTypes.ts](src/reference/ReferenceSourceReaderTypes.ts)
- [src/reference/ReferenceSourceReaderValidate.ts](src/reference/ReferenceSourceReaderValidate.ts)
- [tests/acceptance/applications/JavaScriptModuleLookupCli.test.ts](tests/acceptance/applications/JavaScriptModuleLookupCli.test.ts)
- [tests/acceptance/applications/applicationWorkflowCli.test.ts](tests/acceptance/applications/applicationWorkflowCli.test.ts)
- [tests/acceptance/applications/electronSwitchConditionsCli.test.ts](tests/acceptance/applications/electronSwitchConditionsCli.test.ts)
- [tests/acceptance/applications/javascriptAnalysisLimits.test.ts](tests/acceptance/applications/javascriptAnalysisLimits.test.ts)
- [tests/acceptance/applications/javascriptLiteralPercentPaths.test.ts](tests/acceptance/applications/javascriptLiteralPercentPaths.test.ts)
- [tests/acceptance/applications/javascriptRepeatedResolve.test.ts](tests/acceptance/applications/javascriptRepeatedResolve.test.ts)
- [tests/acceptance/applications/javascriptSourceSelectionCli.test.ts](tests/acceptance/applications/javascriptSourceSelectionCli.test.ts)
- [tests/acceptance/applications/javascriptUnavailableHtmlCli.test.ts](tests/acceptance/applications/javascriptUnavailableHtmlCli.test.ts)
- [tests/acceptance/applications/packageImportAliasesCli.test.ts](tests/acceptance/applications/packageImportAliasesCli.test.ts)
- [tests/acceptance/applications/packageJsonImports.test.ts](tests/acceptance/applications/packageJsonImports.test.ts)
- [tests/acceptance/applications/packageSpecifierSuffixCli.test.ts](tests/acceptance/applications/packageSpecifierSuffixCli.test.ts)
- [tests/acceptance/applications/packageSubpathsCli.test.ts](tests/acceptance/applications/packageSubpathsCli.test.ts)
- [tests/acceptance/applications/packageUrlUnicodeCli.test.ts](tests/acceptance/applications/packageUrlUnicodeCli.test.ts)
- [tests/boundary/cli/electronScopedIpc.test.ts](tests/boundary/cli/electronScopedIpc.test.ts)
- [tests/boundary/cli/electronWrappedCallPaths.test.ts](tests/boundary/cli/electronWrappedCallPaths.test.ts)
- [tests/boundary/cli/javascriptApplicationProgress.test.ts](tests/boundary/cli/javascriptApplicationProgress.test.ts)
- [tests/boundary/cli/javascriptBundlerSelfReferences.test.ts](tests/boundary/cli/javascriptBundlerSelfReferences.test.ts)
- [tests/boundary/cli/javascriptSelfImportRelationships.test.ts](tests/boundary/cli/javascriptSelfImportRelationships.test.ts)
- [tests/boundary/cli/referenceSourceDirectoryImports.test.ts](tests/boundary/cli/referenceSourceDirectoryImports.test.ts)
- [tests/boundary/cli/referenceSourceOptionalRequire.test.ts](tests/boundary/cli/referenceSourceOptionalRequire.test.ts)
- [tests/boundary/cli/workflowInputIdentities.test.ts](tests/boundary/cli/workflowInputIdentities.test.ts)
- [tests/boundary/filesystem/javascript-applications/electronApplicationAnalysis.test.ts](tests/boundary/filesystem/javascript-applications/electronApplicationAnalysis.test.ts)
- [tests/boundary/filesystem/javascript-applications/javascriptApplicationHtmlScriptTypes.test.ts](tests/boundary/filesystem/javascript-applications/javascriptApplicationHtmlScriptTypes.test.ts)
- [tests/boundary/filesystem/javascript-applications/javascriptApplicationService.test.ts](tests/boundary/filesystem/javascript-applications/javascriptApplicationService.test.ts)
- [tests/boundary/filesystem/javascript-applications/javascriptArtifactReconstruction.test.ts](tests/boundary/filesystem/javascript-applications/javascriptArtifactReconstruction.test.ts)
- [tests/boundary/filesystem/javascript-applications/javascriptModuleRelationships.test.ts](tests/boundary/filesystem/javascript-applications/javascriptModuleRelationships.test.ts)
- [tests/boundary/filesystem/javascript-applications/javascriptNonStringPackageMain.test.ts](tests/boundary/filesystem/javascript-applications/javascriptNonStringPackageMain.test.ts)
- [tests/boundary/filesystem/javascriptApplicationInputSelection.test.ts](tests/boundary/filesystem/javascriptApplicationInputSelection.test.ts)
- [tests/boundary/filesystem/javascriptApplicationWorkflows.test.ts](tests/boundary/filesystem/javascriptApplicationWorkflows.test.ts)
- [tests/boundary/filesystem/javascriptArtifactGraphObservationLookup.test.ts](tests/boundary/filesystem/javascriptArtifactGraphObservationLookup.test.ts)
- [tests/boundary/filesystem/javascriptDirectoryCoverage.test.ts](tests/boundary/filesystem/javascriptDirectoryCoverage.test.ts)
- [tests/boundary/filesystem/javascriptExportContainerCoverage.test.ts](tests/boundary/filesystem/javascriptExportContainerCoverage.test.ts)
- [tests/boundary/filesystem/javascriptExportShapeComparison.test.ts](tests/boundary/filesystem/javascriptExportShapeComparison.test.ts)
- [tests/boundary/filesystem/javascriptHtmlEntrypoints.test.ts](tests/boundary/filesystem/javascriptHtmlEntrypoints.test.ts)
- [tests/boundary/filesystem/javascriptHtmlResourcePaths.test.ts](tests/boundary/filesystem/javascriptHtmlResourcePaths.test.ts)
- [tests/boundary/filesystem/javascriptPackageExportTargets.test.ts](tests/boundary/filesystem/javascriptPackageExportTargets.test.ts)
- [tests/boundary/filesystem/javascriptPackagePrecedence.test.ts](tests/boundary/filesystem/javascriptPackagePrecedence.test.ts)
- [tests/boundary/filesystem/javascriptRequireLiteralPaths.test.ts](tests/boundary/filesystem/javascriptRequireLiteralPaths.test.ts)
- [tests/boundary/filesystem/referenceSourceCleanupOwnership.test.ts](tests/boundary/filesystem/referenceSourceCleanupOwnership.test.ts)
- [tests/boundary/filesystem/referenceSourceComputedRequire.test.ts](tests/boundary/filesystem/referenceSourceComputedRequire.test.ts)
- [tests/boundary/filesystem/referenceSourceDockerfileLanguage.test.ts](tests/boundary/filesystem/referenceSourceDockerfileLanguage.test.ts)
- [tests/boundary/filesystem/referenceSourceDynamicImports.test.ts](tests/boundary/filesystem/referenceSourceDynamicImports.test.ts)
- [tests/boundary/filesystem/referenceSourceFailureDetails.test.ts](tests/boundary/filesystem/referenceSourceFailureDetails.test.ts)
- [tests/boundary/filesystem/referenceSourceGitPaths.test.ts](tests/boundary/filesystem/referenceSourceGitPaths.test.ts)
- [tests/boundary/filesystem/referenceSourceIgnorePolicy.test.ts](tests/boundary/filesystem/referenceSourceIgnorePolicy.test.ts)
- [tests/boundary/filesystem/referenceSourceImport.test.ts](tests/boundary/filesystem/referenceSourceImport.test.ts)
- [tests/boundary/filesystem/referenceSourceLoaderConstructors.test.ts](tests/boundary/filesystem/referenceSourceLoaderConstructors.test.ts)
- [tests/boundary/filesystem/referenceSourceMetadataCleanup.test.ts](tests/boundary/filesystem/referenceSourceMetadataCleanup.test.ts)
- [tests/boundary/filesystem/referenceSourceReader.test.ts](tests/boundary/filesystem/referenceSourceReader.test.ts)
- [tests/boundary/filesystem/referenceSourceRecovery.test.ts](tests/boundary/filesystem/referenceSourceRecovery.test.ts)
- [tests/boundary/filesystem/referenceSourceShadowedRequire.test.ts](tests/boundary/filesystem/referenceSourceShadowedRequire.test.ts)
- [tests/boundary/filesystem/referenceSourceTypeScriptExtensions.test.ts](tests/boundary/filesystem/referenceSourceTypeScriptExtensions.test.ts)
- [tests/boundary/filesystem/referenceSourceUnreadableDirectories.test.ts](tests/boundary/filesystem/referenceSourceUnreadableDirectories.test.ts)
- [tests/boundary/javascript/javascriptApplicationCancellation.test.ts](tests/boundary/javascript/javascriptApplicationCancellation.test.ts)
- [tests/boundary/javascript/packageConditionalExports.test.ts](tests/boundary/javascript/packageConditionalExports.test.ts)
- [tests/boundary/javascript/packageImportAliases.test.ts](tests/boundary/javascript/packageImportAliases.test.ts)
- [tests/boundary/javascript/packageMainHostPaths.test.ts](tests/boundary/javascript/packageMainHostPaths.test.ts)
- [tests/boundary/mcp/applicationExportShapeMcp.test.ts](tests/boundary/mcp/applicationExportShapeMcp.test.ts)
- [tests/boundary/process/javascriptSourceModes.test.ts](tests/boundary/process/javascriptSourceModes.test.ts)
- [tests/fixtures/javascriptArtifactGraph.ts](tests/fixtures/javascriptArtifactGraph.ts)
- [tests/process-global/javascriptJsonDocumentFailures.test.ts](tests/process-global/javascriptJsonDocumentFailures.test.ts)

</details>



## Purpose and Scope

This page details REA's application-level workflows, focusing on how it projects application graphs, traces features, compares versions, reconstructs JavaScript artifacts, resolves module paths, and handles reference source imports and classification. It provides technical implementation details, data flow architectures, and key functions across the application and domain layers.

Sources:
- [src/application/javascript/JavaScriptArtifactReconstruction.ts:87-94]()
- [src/application/ReferenceSourceImportEntries.ts:29-34]()

## Application Graph Projection

REA projects application graphs for various platforms, including Android and Apple packages, transforming authenticated inventory evidence into structured graph representations.

For Android applications, `projectAndroidApplicationEvidence` processes inputs conforming to `androidApplicationProjectionInputSchema` to produce an Android application graph. For Apple applications, `projectAppleApplicationEvidence` consumes `appleApplicationProjectionInputSchema`. These operations are exposed via CLI endpoints `project-android-application-graph` and `project-apple-application-graph`.

Android manifests are parsed according to `androidManifestSchema`, extracting activity, service, receiver, and provider declarations. Mobile resources are classified via `classifyMobileResource`.

### Android Application Graph Projection Code-Space Flow

```mermaid
graph TD
    AndroidArtifact["AndroidArtifact"] --> JadxProvider["JadxProvider"];
    JadxProvider --> ApkInventoryEvidence["ApkInventoryEvidence"];
    ApkInventoryEvidence --> projectAndroidApplicationEvidence["projectAndroidApplicationEvidence"];
    projectAndroidApplicationEvidence --> androidApplicationProjectionInputSchema["androidApplicationProjectionInputSchema"];
    androidApplicationProjectionInputSchema --> AndroidApplicationGraph["AndroidApplicationGraph"];
    AndroidApplicationGraph --> CliOutputOrMcpResult["CliOutputOrMcpResult"];
```

Sources:
- [src/domain/mobileApplicationInvestigation.ts:22-33]()
- [src/domain/mobileApplicationInvestigation.ts:131-145]()

## `trace_application_feature`

The `trace_application_feature` tool traces a typed literal seed through an authenticated JavaScript Application Graph to establish feature reachability and dependency scopes.

The tool consumes `traceApplicationFeatureRequestSchema`, which handles inline evidence or references to retained store entries. The output is validated against `applicationFeatureTraceResultSchema`. Execution is handled by `traceApplicationFeatureEvidenceValidated`.

### `trace_application_feature` Data Flow

```mermaid
graph TD
    UserInput["UserInputCliOrMcp"] --> RequestSchema["traceApplicationFeatureRequestSchema"];
    RequestSchema --> ValidatedInput["traceApplicationFeatureEvidenceValidated"];
    ValidatedInput --> FeatureTraceLogic["FeatureTraceLogic"];
    FeatureTraceLogic --> ResultSchema["applicationFeatureTraceResultSchema"];
    ResultSchema --> Output["CliOutputOrMcpResult"];
```

Sources:
- [tests/acceptance/applications/applicationEvidenceMcp.test.ts:52-67]()

## `compare_application_versions`

This tool compares two JavaScript Application Graph versions, identifying added, removed, changed, and unknown entities using comparison identity tiers such as exact digests, module source digests, source-map identities, structural fingerprints, and non-module semantic keys.

Input validation is governed by `compareApplicationVersionsRequestSchema`, and results adhere to `applicationVersionComparisonResultSchema`. Execution runs through `compareApplicationVersionsEvidenceValidated`.

### `compare_application_versions` Data Flow

```mermaid
graph TD
    UserInput["UserInputCliOrMcp"] --> RequestSchema["compareApplicationVersionsRequestSchema"];
    RequestSchema --> ValidatedInput["compareApplicationVersionsEvidenceValidated"];
    ValidatedInput --> ComparisonLogic["ComparisonLogic"];
    ComparisonLogic --> ResultSchema["applicationVersionComparisonResultSchema"];
    ResultSchema --> Output["CliOutputOrMcpResult"];
```

Sources:
- [tests/acceptance/applications/applicationEvidenceMcp.test.ts:69-85]()

## `compare_source_to_bundle`

The `compare_source_to_bundle` tool compares a cryptographic `HistoricalSourceGraph` against JavaScript Application Graph Evidence. It classifies file relationships using exact digests, source-map paths, current paths, and basenames into states such as unchanged, modified, removed, split, merged, or unknown.

Input validation uses `compareSourceToBundleRequestSchema`, and output formatting uses `sourceToBundleComparisonResultSchema`. The workflow is orchestrated by `compareSourceToBundleEvidenceValidated`.

### `compare_source_to_bundle` Data Flow

```mermaid
graph TD
    UserInput["UserInputCliOrMcp"] --> RequestSchema["compareSourceToBundleRequestSchema"];
    RequestSchema --> ValidatedInput["compareSourceToBundleEvidenceValidated"];
    ValidatedInput --> ComparisonLogic["ComparisonLogic"];
    ComparisonLogic --> ResultSchema["sourceToBundleComparisonResultSchema"];
    ResultSchema --> Output["CliOutputOrMcpResult"];
```

Sources:
- [tests/acceptance/applications/applicationEvidenceMcp.test.ts:87-102]()

## Reference Source Import and Classification

`importReferenceSource` imports reference source directories into a historical source graph without executing source code or invoking network hooks. Policy enforcement and ignore patterns are applied via `prepareReferenceSourceImport`.

The processing sequence consists of:
1. **Preparation**: `prepareReferenceSourceImport` evaluates secret patterns and ignore lists.
2. **Reading**: Filesystem traversal occurs via `readReferenceSource` and `traverseDirectory` [src/reference/ReferenceSourceReaderEntries.ts:62-65]().
3. **VCS Lookup**: `readReferenceSourceVcs` collects repository state.
4. **Parsing**: `parseReferenceSourceEntries` [src/application/ReferenceSourceImportEntries.ts:29-34]() processes entries, extracting module imports and tracking parse failures.
5. **Normalization**: Failures are normalized via `normalizeHistoricalSourceParseFailures`, and relationships are deduplicated.
6. **Graph Construction**: `createHistoricalSourceGraph` constructs the validated `HistoricalSourceGraph` governed by `historicalSourceGraphSchema`.

Files are classified into roles (`source`, `test`, `config`, `manifest`, `generated`, `vendor`, `documentation`, `unknown`) using strict validation rules. Entry failure recovery projections are computed by `projectReferenceSourceEntryFailure` [src/application/ReferenceSourceImportEntries.ts:37-40]().

Sources:
- [src/application/ReferenceSourceImportEntries.ts:29-55]()
- [src/reference/ReferenceSourceReaderEntries.ts:62-65]()

## JavaScript Artifact Reconstruction and Path Resolution

REA reconstructs JavaScript ASAR archives and directory applications via `reconstructJavaScriptArtifact` [src/application/javascript/JavaScriptArtifactReconstruction.ts:87-94]().

Path resolution is managed by `resolveArtifactPathByContext` using `ResolveArtifactPathInput` [src/application/javascript/JavaScriptArtifactPathResolution.ts:87-109](). It resolves module specifiers, entrypoints, and filesystem references. Semantic analysis is bounded by resource controls to enforce memory ceilings.

### JavaScript Reconstruction Code-Space Flow

```mermaid
graph TD
    RawInputPath["raw_input_path"] --> reconstructJavaScriptArtifact["reconstructJavaScriptArtifact"];
    reconstructJavaScriptArtifact --> scanCanonicalArtifactInventoryInScope["scanCanonicalArtifactInventoryInScope"];
    scanCanonicalArtifactInventoryInScope --> readJavaScriptArtifactFiles["readJavaScriptArtifactFiles"];
    readJavaScriptArtifactFiles --> analyzeAndAdoptJavaScriptArtifactFiles["analyzeAndAdoptJavaScriptArtifactFiles"];
    analyzeAndAdoptJavaScriptArtifactFiles --> resolveArtifactPathByContext["resolveArtifactPathByContext"];
    resolveArtifactPathByContext --> buildJavaScriptSemanticGraph["buildJavaScriptSemanticGraph"];
    buildJavaScriptSemanticGraph --> JavaScriptArtifactReconstructionResult["JavaScriptArtifactReconstructionResult"];
```

Sources:
- [src/application/javascript/JavaScriptArtifactReconstruction.ts:87-94]()
- [src/application/javascript/JavaScriptArtifactPathResolution.ts:87-109]()

## Electron Boundary Call Paths

Electron applications are inspected for inter-process communication (IPC) boundaries and context bridge exposures. The analysis tracks control flow predicates (such as `switch` statements and conditional guards) around `contextBridge.exposeInMainWorld` and `ipcRenderer.invoke` calls using static analysis rules implemented in `src/domain/javascript/electronWrappedCallPaths.ts` [src/domain/javascript/electronWrappedCallPaths.ts:1-55](). Call paths record execution conditions, IPC channels, and operational modes across main and renderer bundles.

Sources:
- [src/domain/javascript/electronWrappedCallPaths.ts:1-55]()

---

# Page: Web Network Captures and Script Export

# Web Network Captures and Script Export

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/guides/web/browser-observation.md](docs/guides/web/browser-observation.md)
- [src/application/WebNetworkCaptureService.test.ts](src/application/WebNetworkCaptureService.test.ts)
- [src/application/WebNetworkCaptureService.ts](src/application/WebNetworkCaptureService.ts)
- [src/application/WebScriptExportService.ts](src/application/WebScriptExportService.ts)
- [src/application/javascript/JavaScriptArtifactAnalysis.sourceMaps.test.ts](src/application/javascript/JavaScriptArtifactAnalysis.sourceMaps.test.ts)
- [src/application/javascript/JavaScriptArtifactAnalysis.ts](src/application/javascript/JavaScriptArtifactAnalysis.ts)
- [src/application/javascript/JavaScriptArtifactAnalysisTypes.ts](src/application/javascript/JavaScriptArtifactAnalysisTypes.ts)
- [src/application/process/ProcessCli.ts](src/application/process/ProcessCli.ts)
- [src/application/process/ProcessEvidence.ts](src/application/process/ProcessEvidence.ts)
- [src/artifacts/ArtifactPaths.test.ts](src/artifacts/ArtifactPaths.test.ts)
- [src/artifacts/ArtifactPaths.ts](src/artifacts/ArtifactPaths.ts)
- [src/artifacts/SafeOutputTree.ts](src/artifacts/SafeOutputTree.ts)
- [src/artifacts/SafeOutputTreeCleanup.ts](src/artifacts/SafeOutputTreeCleanup.ts)
- [src/artifacts/SafeOutputTreeCreationFailure.ts](src/artifacts/SafeOutputTreeCreationFailure.ts)
- [src/artifacts/SafeOutputTreeIdentity.ts](src/artifacts/SafeOutputTreeIdentity.ts)
- [src/artifacts/SafeOutputTreeReadback.ts](src/artifacts/SafeOutputTreeReadback.ts)
- [src/artifacts/javascript/JavaScriptSourceAnalysis.ts](src/artifacts/javascript/JavaScriptSourceAnalysis.ts)
- [src/browser/WebSourceMapFetcher.test.ts](src/browser/WebSourceMapFetcher.test.ts)
- [src/browser/WebSourceMapFetcher.ts](src/browser/WebSourceMapFetcher.ts)
- [src/browser/assets/PublishWebScripts.ts](src/browser/assets/PublishWebScripts.ts)
- [src/browser/history/CaptureFailures.test.ts](src/browser/history/CaptureFailures.test.ts)
- [src/browser/history/CaptureFailures.ts](src/browser/history/CaptureFailures.ts)
- [src/browser/history/HistoricalCaptureDecoder.ts](src/browser/history/HistoricalCaptureDecoder.ts)
- [src/browser/history/HistoricalCaptureReply.test.ts](src/browser/history/HistoricalCaptureReply.test.ts)
- [src/browser/history/HistoricalCaptureReply.ts](src/browser/history/HistoricalCaptureReply.ts)
- [src/cli/processCommands.ts](src/cli/processCommands.ts)
- [src/cli/webScriptCommands.ts](src/cli/webScriptCommands.ts)
- [src/domain/artifactPartialObservation.ts](src/domain/artifactPartialObservation.ts)
- [src/domain/javascript/javascriptRuntimeReconciliationSchemas.ts](src/domain/javascript/javascriptRuntimeReconciliationSchemas.ts)
- [src/domain/javascript/javascriptSourceMapPaths.ts](src/domain/javascript/javascriptSourceMapPaths.ts)
- [src/domain/javascript/sourceToBundleComparison.test.ts](src/domain/javascript/sourceToBundleComparison.test.ts)
- [src/domain/javascript/sourceToBundleComparison.ts](src/domain/javascript/sourceToBundleComparison.ts)
- [src/domain/javascript/sourceToBundleComparisonSchemas.ts](src/domain/javascript/sourceToBundleComparisonSchemas.ts)
- [src/domain/javascript/sourceToBundleSignals.ts](src/domain/javascript/sourceToBundleSignals.ts)
- [src/domain/process/processCaptureParsing.ts](src/domain/process/processCaptureParsing.ts)
- [src/domain/sourceMapEnvelope.test.ts](src/domain/sourceMapEnvelope.test.ts)
- [src/domain/sourceMapEnvelope.ts](src/domain/sourceMapEnvelope.ts)
- [src/domain/urlComponents.test.ts](src/domain/urlComponents.test.ts)
- [src/domain/urlComponents.ts](src/domain/urlComponents.ts)
- [src/domain/webBundleAnalysis.ts](src/domain/webBundleAnalysis.ts)
- [src/domain/webScriptExportError.ts](src/domain/webScriptExportError.ts)
- [src/domain/webScriptExportPlan.test.ts](src/domain/webScriptExportPlan.test.ts)
- [src/domain/webScriptExportPlan.ts](src/domain/webScriptExportPlan.ts)
- [src/javascript/analysis/JavaScriptAnalysisWorkerServer.test.ts](src/javascript/analysis/JavaScriptAnalysisWorkerServer.test.ts)
- [src/javascript/sourceMaps/DecodedSourceMap.ts](src/javascript/sourceMaps/DecodedSourceMap.ts)
- [src/javascript/sourceMaps/SourceMapCodecProcess.ts](src/javascript/sourceMaps/SourceMapCodecProcess.ts)
- [src/javascript/sourceMaps/SourceMapFormat.ts](src/javascript/sourceMaps/SourceMapFormat.ts)
- [src/javascript/sourceMaps/TraceSourceMap.test.ts](src/javascript/sourceMaps/TraceSourceMap.test.ts)
- [src/javascript/sourceMaps/TraceSourceMap.ts](src/javascript/sourceMaps/TraceSourceMap.ts)
- [src/server/registerProcessComparisonTool.ts](src/server/registerProcessComparisonTool.ts)
- [src/server/registerWebScriptTool.ts](src/server/registerWebScriptTool.ts)
- [tests/acceptance/applications/sourceMapPrefixCli.test.ts](tests/acceptance/applications/sourceMapPrefixCli.test.ts)
- [tests/acceptance/applications/webScriptPortablePathsCli.test.ts](tests/acceptance/applications/webScriptPortablePathsCli.test.ts)
- [tests/boundary/browser/historicalCaptureDecoder.test.ts](tests/boundary/browser/historicalCaptureDecoder.test.ts)
- [tests/boundary/browser/webSourceMapFetcher.test.ts](tests/boundary/browser/webSourceMapFetcher.test.ts)
- [tests/boundary/browser/webSourceMapNestedCoordinates.test.ts](tests/boundary/browser/webSourceMapNestedCoordinates.test.ts)
- [tests/boundary/cli/webScriptSelectionCli.test.ts](tests/boundary/cli/webScriptSelectionCli.test.ts)
- [tests/boundary/filesystem/artifactInventoryEntryOrder.test.ts](tests/boundary/filesystem/artifactInventoryEntryOrder.test.ts)
- [tests/boundary/filesystem/javascript-applications/javascriptApplicationSourceMapMappings.test.ts](tests/boundary/filesystem/javascript-applications/javascriptApplicationSourceMapMappings.test.ts)
- [tests/boundary/filesystem/processCliFileInput.test.ts](tests/boundary/filesystem/processCliFileInput.test.ts)
- [tests/boundary/filesystem/safeOutputTree.test.ts](tests/boundary/filesystem/safeOutputTree.test.ts)
- [tests/boundary/filesystem/sourceToBundlePaths.test.ts](tests/boundary/filesystem/sourceToBundlePaths.test.ts)
- [tests/boundary/filesystem/webScriptExport.test.ts](tests/boundary/filesystem/webScriptExport.test.ts)
- [tests/boundary/javascript/sourceMapDecoder.test.ts](tests/boundary/javascript/sourceMapDecoder.test.ts)
- [tests/boundary/mcp/processComparisonDiagnosticsMcp.test.ts](tests/boundary/mcp/processComparisonDiagnosticsMcp.test.ts)
- [tests/boundary/mcp/webScriptSelectionMcp.test.ts](tests/boundary/mcp/webScriptSelectionMcp.test.ts)
- [tests/boundary/process/ProcessEvidence.host.test.ts](tests/boundary/process/ProcessEvidence.host.test.ts)
- [tests/boundary/process/cliEnvironmentSeam.test.ts](tests/boundary/process/cliEnvironmentSeam.test.ts)
- [tests/boundary/process/darwinHelperCache.test.ts](tests/boundary/process/darwinHelperCache.test.ts)
- [tests/boundary/process/desktopBuildOwnedCommand.test.ts](tests/boundary/process/desktopBuildOwnedCommand.test.ts)
- [tests/boundary/process/ghidraJavaProbePreparation.test.ts](tests/boundary/process/ghidraJavaProbePreparation.test.ts)
- [tests/boundary/process/processCli.test.ts](tests/boundary/process/processCli.test.ts)
- [tests/boundary/process/processHostIdentity.test.ts](tests/boundary/process/processHostIdentity.test.ts)
- [tests/boundary/process/sourceMapUncHosts.test.ts](tests/boundary/process/sourceMapUncHosts.test.ts)
- [tests/boundary/providers/native/artifactProvider.archiveSafety.test.ts](tests/boundary/providers/native/artifactProvider.archiveSafety.test.ts)
- [tests/boundary/providers/native/artifactProvider.failureDetail.test.ts](tests/boundary/providers/native/artifactProvider.failureDetail.test.ts)
- [tests/fixtures/artifactEntryOrder.ts](tests/fixtures/artifactEntryOrder.ts)
- [tests/support/applicationSessionFixture.ts](tests/support/applicationSessionFixture.ts)

</details>



## Purpose and Scope

This page details the implementation of historical network capture ingestion (HAR, mitmproxy, Fiddler SAZ, qlog), network packet handling, web script publication/export workflows, automated JavaScript bundle recovery via the Wakaru provider, and secure remote source map fetching and validation.

---

## 1. Historical Capture Ingestion (HAR and Qlog)

REA processes historical network traces offline without initializing a browser runtime or active proxy listener `[docs/web-network-captures.md:1-5]`. Ingestion services validate, project, and structure records from standards-compliant files into canonical evidence structures.

The HTTP Archive (HAR) ingestion pipeline relies on `decodeHarCapture` defined in `[src/browser/history/HarCapture.ts:29-102]`. It uses `lossless-json` to preserve large integer precision and `ajv` schemas pinned to `har-schema@2.0.0` `[docs/web-network-captures.md:58-60]`.

Key steps in `decodeHarCapture` (`[src/browser/history/HarCapture.ts:30-104]()`):
1. Parses raw JSON input using `parseCaptureJson` `[src/browser/history/CaptureJson.ts]()`.
2. Validates version constraints (requiring HAR 1.2 profile) `[docs/web-network-captures.md:44-49]`.
3. Evaluates structural sensitive value exclusions `[src/browser/history/HarCapture.ts:51-53]`.
4. Projects individual entries into `WebNetworkCaptureRecord` objects containing ordinals, JSON pointers, binary field descriptors, and redactions `[src/browser/history/HarCapture.ts:59-90]`.

Similarly, qlog capture ingestion decodes QUIC/HTTP/3 trace logs via `[src/browser/history/QlogCapture.ts]()`, preserving event groupings and sequencing without network interaction. `HistoricalCaptureDecoder` orchestrates multi-format fallback and runtime environment isolation `[src/browser/history/HistoricalCaptureDecoder.ts]`.

Diagram: Capture Ingestion Code Space
```mermaid
graph TD
  subgraph "CaptureIngestionCodeSpace"
  A["parseCaptureJson src/browser/history/CaptureJson.ts"] -->|Raw Object| B["decodeHarCapture src/browser/history/HarCapture.ts"]
  B --> C["createHarValidator src/browser/history/HarSchema.ts"]
  C --> D["WebNetworkCaptureRecord src/domain/webNetworkCapture.ts"]
  E["HistoricalCaptureDecoder src/browser/history/HistoricalCaptureDecoder.ts"] --> B
  end
```
Sources: `src/browser/history/HarCapture.ts:29-102`, `src/browser/history/HarSchema.ts`, `src/browser/history/HistoricalCaptureDecoder.ts`, `docs/web-network-captures.md:1-60`

---

## 2. mitmproxy, Fiddler, and Pcap Capture Bridges

Native mitmproxy trace inspection requires an external `mitmdump` executable (pinned to version 12.2.3 on Linux) configured via environment variables `[docs/web-network-captures.md:80-84]`. `MitmproxyCaptureAdapter` handles executable validation, symlink verification, and command preparation `[tests/boundary/browser/historicalCaptureDecoder.test.ts:39-70]()`.

The bridge logic in `[bridge/mitmproxy/capture.py]()` reads raw flow files using the upstream `mitmproxy.io.tnetstring` decoder without performing full `FlowReader` migrations or state conversions `[docs/web-network-captures.md:86-90]`.

Fiddler Session Archive Zip (`.saz`) files are ingested directly by REA's internal ZIP readers (`[src/artifacts/ArtifactReader.ts]()`). The decoder associates `raw/<id>_c.txt` (requests), `_s.txt` (responses), and `_m.xml` (metadata) entries by filename stem while verifying archive size constraints. Pcap network packet files are similarly parsed through specialized binary capture adapters `[src/domain/investigationProviders.ts]()`.

Diagram: Native Capture Bridges Code Space
```mermaid
graph TD
  subgraph "NativeBridgesCodeSpace"
  F1[".mitmFile"] -->|REA_MITMDUMP_COMMAND| F2["MitmproxyCaptureAdapter tests/boundary/browser/historicalCaptureDecoder.test.ts"]
  F2 --> F3["bridge/mitmproxy/capture.py"]
  F3 --> F4["RawFlowRecords"]
  S1[".sazArchive"] --> S2["ArtifactReader src/artifacts/ArtifactReader.ts"]
  S2 --> S3["StemPairingAndXmlMetadata"]
  end
```
Sources: `docs/web-network-captures.md:80-125`, `bridge/mitmproxy/capture.py`, `src/artifacts/ArtifactReader.ts`, `tests/boundary/browser/historicalCaptureDecoder.test.ts:39-70`

---

## 3. Web Script Export and Publication Services

The web script export workflow extracts script assets from recorded sessions or browser captures and materializes them into a structured output directory.

Entry point `exportWebScripts` in `[src/application/WebScriptExportService.ts:69-80]` validates absolute input paths, reads capture bytes within an `ArtifactResourceScope`, and invokes `publishWebScripts` `[src/application/WebScriptExportService.ts:120-123]`.

Diagram: Web Script Export Code Space
```mermaid
graph TD
  subgraph "WebScriptExportCodeSpace"
  I["RawInput"] --> V["exportWebScripts src/application/WebScriptExportService.ts"]
  V --> P["prepareCapture src/application/WebScriptExportService.ts"]
  P --> Pub["publishWebScripts src/browser/assets/PublishWebScripts.ts"]
  Pub --> Tree["SafeOutputTree src/artifacts/SafeOutputTree.ts"]
  Tree --> Manifest["manifest.json src/domain/webScriptExport.ts"]
  end
```
Sources: `src/application/WebScriptExportService.ts:59-129`, `src/browser/assets/PublishWebScripts.ts:39-147`, `tests/boundary/filesystem/webScriptExport.test.ts:1-177`

`publishWebScripts` executes within an atomic transaction managed by `SafeOutputTree` `[src/artifacts/SafeOutputTree.ts:66-88]`. It generates a `manifest.json` cataloging every exported script, byte hashes, capture provenance, and known analysis limitations `[src/browser/assets/PublishWebScripts.ts:89-112]`. Case-distinct path collisions or query variants are isolated automatically to prevent filesystem overwrite errors `[src/browser/assets/PublishWebScripts.ts:33]()`.

Sources: `src/browser/assets/PublishWebScripts.ts:25-147`, `src/domain/webScriptExport.ts`, `tests/boundary/filesystem/webScriptExport.test.ts:1-115`, `src/artifacts/SafeOutputTree.ts:66-88`

---

## 4. JavaScript Source Recovery via Wakaru Provider

When analyzing obfuscated, packed, or bundled JavaScript artifacts, REA uses the `WakaruProvider` class defined in `[src/javascript/recovery/WakaruProvider.ts:43-60]` to decompile and reconstruct source modules.

`WakaruProvider` implements `JavaScriptRecoveryPort` `[src/javascript/recovery/WakaruProvider.ts:4]`, serializing recovery tasks through a promise tail (`#tail`) to coordinate concurrent invocations safely `[src/javascript/recovery/WakaruProvider.ts:44-95]`.

Diagram: Wakaru Provider Code Space
```mermaid
graph TD
  subgraph "WakaruProviderCodeSpace"
  R1["WakaruProvider.recover src/javascript/recovery/WakaruProvider.ts"] --> R2["resolveWakaruCommand src/javascript/recovery/WakaruCommand.ts"]
  R2 --> R3["snapshotRecoveryInputs src/javascript/recovery/RecoveryFiles.ts"]
  R3 --> R4["prepareWakaruExecution src/javascript/recovery/WakaruExecution.ts"]
  R4 --> R5["SafeOutputTree.commit src/artifacts/SafeOutputTree.ts"]
  end
```
Sources: `src/javascript/recovery/WakaruProvider.ts:43-146`, `src/javascript/recovery/WakaruCommand.ts`, `src/javascript/recovery/WakaruExecution.ts`

During execution, `WakaruProvider`:
1. Checks cancellation tokens and time budgets `[src/javascript/recovery/WakaruProvider.ts:107-109]`.
2. Resolves the Wakaru engine binary path via `resolveWakaruCommand` `[src/javascript/recovery/WakaruProvider.ts:110]`.
3. Creates a temporary workspace directory (`mkdtemp`) for staging inputs and output modules `[src/javascript/recovery/WakaruProvider.ts:111-115]`.
4. Snapshots target scripts via `snapshotRecoveryInputs` `[src/javascript/recovery/WakaruProvider.ts:116-120]`.
5. Invokes `prepareWakaruExecution` to run the decompiler subprocess `[src/javascript/recovery/WakaruProvider.ts:131-141]`.
6. Commits verified outputs to the destination via `SafeOutputTree` or performs rollback cleanup on failure `[src/javascript/recovery/WakaruProvider.ts:146-174]`.

Sources: `src/javascript/recovery/WakaruProvider.ts:43-193`, `src/javascript/recovery/WakaruCommand.ts`, `src/javascript/recovery/WakaruExecution.ts`

---

## 5. Web Source Map Fetching and Decoding

REA supports fetching and decoding remote or local source maps associated with web scripts via `fetchWebSourceMaps` `[src/browser/WebSourceMapFetcher.ts:104-109]`. 

Input constraints and timeouts are configured through `analyzeWebBundleInputSchema` where `DEFAULT_SOURCE_MAP_FETCH_TIMEOUT_MS` bounds network operations to 30 seconds (`[src/domain/webBundleAnalysis.ts:33-34]()`). The parser and decoder enforce memory and structural safety bounds defined in `SourceMapLimits` (`[src/javascript/sourceMaps/SourceMapFormat.ts:61-68]()`).

Diagram: Web Source Map Fetching Code Space
```mermaid
graph TD
  subgraph "SourceMapFetcherCodeSpace"
  S1["fetchWebSourceMaps src/browser/WebSourceMapFetcher.ts"] --> S2["resolveJavaScriptSourceMapUrl src/domain/javascript/javascriptSourceMapPaths.ts"]
  S2 --> S3["SourceMapFormatFailure src/javascript/sourceMaps/SourceMapFormat.ts"]
  S3 --> S4["webSourceMapsSchema src/domain/webBundleAnalysis.ts"]
  end
```
Sources: `src/browser/WebSourceMapFetcher.ts:104-109`, `src/domain/webBundleAnalysis.ts:33-34`, `src/javascript/sourceMaps/SourceMapFormat.ts:61-68`, `tests/boundary/browser/webSourceMapFetcher.test.ts:1-35`

---

# Page: Agent Environments and Environment State

# Agent Environments and Environment State

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/reverse-engineer-anything/references/javascript-applications.md](.agents/skills/reverse-engineer-anything/references/javascript-applications.md)
- [docs/specs/agent-environments/state-writes/spec.md](docs/specs/agent-environments/state-writes/spec.md)
- [src/application/analysisView/AnalysisViewService.test.ts](src/application/analysisView/AnalysisViewService.test.ts)
- [src/application/analysisView/AnalysisViewService.ts](src/application/analysisView/AnalysisViewService.ts)
- [src/application/analysisView/JavaScriptProvenanceViews.test.ts](src/application/analysisView/JavaScriptProvenanceViews.test.ts)
- [src/application/environment/environmentBuild.test.ts](src/application/environment/environmentBuild.test.ts)
- [src/application/environment/environmentState.test.ts](src/application/environment/environmentState.test.ts)
- [src/application/environment/environmentStateDocument.ts](src/application/environment/environmentStateDocument.ts)
- [src/application/environment/environmentStateStore.ts](src/application/environment/environmentStateStore.ts)
- [src/application/environment/environmentStateWriteRefusals.test.ts](src/application/environment/environmentStateWriteRefusals.test.ts)
- [src/application/environment/environmentToolAnswer.ts](src/application/environment/environmentToolAnswer.ts)
- [src/contracts/analysisViewToolContracts.ts](src/contracts/analysisViewToolContracts.ts)
- [src/contracts/compactInputSchema.test.ts](src/contracts/compactInputSchema.test.ts)
- [src/contracts/compactInputSchema.ts](src/contracts/compactInputSchema.ts)
- [src/contracts/inputSchemaPresentation.ts](src/contracts/inputSchemaPresentation.ts)
- [src/contracts/jsonSchemaKeywords.ts](src/contracts/jsonSchemaKeywords.ts)
- [src/contracts/toolInputReferences.test.ts](src/contracts/toolInputReferences.test.ts)
- [src/contracts/toolOutputReferences.test.ts](src/contracts/toolOutputReferences.test.ts)
- [src/contracts/toolSchemaMetadata.ts](src/contracts/toolSchemaMetadata.ts)
- [src/domain/analysisSnapshot.test.ts](src/domain/analysisSnapshot.test.ts)
- [src/domain/analysisSnapshot.ts](src/domain/analysisSnapshot.ts)
- [src/domain/analysisView/analysisView.test.ts](src/domain/analysisView/analysisView.test.ts)
- [src/domain/analysisView/analysisView.ts](src/domain/analysisView/analysisView.ts)
- [src/domain/analysisView/analysisViewRequest.ts](src/domain/analysisView/analysisViewRequest.ts)
- [src/domain/analysisView/analysisViewResult.ts](src/domain/analysisView/analysisViewResult.ts)
- [src/domain/analysisView/binaryLayoutView.ts](src/domain/analysisView/binaryLayoutView.ts)
- [src/domain/analysisView/environmentStateWriteDocument.ts](src/domain/analysisView/environmentStateWriteDocument.ts)
- [src/domain/analysisView/environmentStateWrites.ts](src/domain/analysisView/environmentStateWrites.ts)
- [src/domain/analysisView/javascriptApplicationView.ts](src/domain/analysisView/javascriptApplicationView.ts)
- [src/domain/analysisView/javascriptModuleReferences.ts](src/domain/analysisView/javascriptModuleReferences.ts)
- [src/domain/analysisView/nativeFunctionView.ts](src/domain/analysisView/nativeFunctionView.ts)
- [src/domain/analysisView/sourceToBundleView.ts](src/domain/analysisView/sourceToBundleView.ts)
- [src/domain/desktop/appTaskReaders.ts](src/domain/desktop/appTaskReaders.ts)
- [src/domain/evidence.test.ts](src/domain/evidence.test.ts)
- [src/domain/evidence.ts](src/domain/evidence.ts)
- [src/domain/evidenceSubject.test.ts](src/domain/evidenceSubject.test.ts)
- [src/domain/evidenceSubject.ts](src/domain/evidenceSubject.ts)
- [src/domain/jsonSerialization.test.ts](src/domain/jsonSerialization.test.ts)
- [src/domain/jsonSerialization.ts](src/domain/jsonSerialization.ts)
- [src/domain/jsonValue.test.ts](src/domain/jsonValue.test.ts)
- [src/domain/jsonValue.ts](src/domain/jsonValue.ts)
- [src/domain/portableBundleName.ts](src/domain/portableBundleName.ts)
- [tests/boundary/cli/analysisViewCli.test.ts](tests/boundary/cli/analysisViewCli.test.ts)
- [tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts](tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts)
- [tests/boundary/mcp/analysisViewMcp.test.ts](tests/boundary/mcp/analysisViewMcp.test.ts)
- [tests/boundary/mcp/browserComparisonInput.test.ts](tests/boundary/mcp/browserComparisonInput.test.ts)
- [tests/boundary/mcp/compactInputSchemaMcp.test.ts](tests/boundary/mcp/compactInputSchemaMcp.test.ts)
- [tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts](tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts)
- [tests/boundary/mcp/evidenceBundleInline.test.ts](tests/boundary/mcp/evidenceBundleInline.test.ts)
- [tests/boundary/mcp/outputSchemaSemanticConstraints.test.ts](tests/boundary/mcp/outputSchemaSemanticConstraints.test.ts)
- [tests/boundary/mcp/outputValidatorReuse.test.ts](tests/boundary/mcp/outputValidatorReuse.test.ts)
- [tests/boundary/mcp/toolSchemaValidity.test.ts](tests/boundary/mcp/toolSchemaValidity.test.ts)
- [tests/boundary/providers/desktopTaskPython.test.ts](tests/boundary/providers/desktopTaskPython.test.ts)
- [tests/boundary/providers/desktopTaskReaderAdmission.test.ts](tests/boundary/providers/desktopTaskReaderAdmission.test.ts)
- [tests/fixtures/composedWorkflowEvidence.ts](tests/fixtures/composedWorkflowEvidence.ts)
- [tests/fixtures/mcpClientSchemaConstraints.ts](tests/fixtures/mcpClientSchemaConstraints.ts)

</details>



## Purpose and Scope

This page documents REA's agent environment builder, state management subsystem, and desktop application task environments (`docs/agent-environments.md`, `src/application/environment`, `src/domain/analysisView/environmentState*`, and `src/desktop`). REA converts recorded web network captures (such as `.har` files or browser scenario recordings) and desktop application execution traces into offline, agent-callable evaluation environments and Model Context Protocol (MCP) servers. This subsystem extracts state from read observations, projects environment state views, enforces write rules and gates via `EnvironmentStateExtraction`, and runs mock or state-backed APIs alongside desktop app task environments without requiring live target connectivity.

---

## 1. CLI Commands and End-to-End Environment Pipelines

REA provides primary command-line operations for agent environments: `environment-build`, `environment-serve`, and `environment-export` [docs/agent-environments.md:10-24](). 

- **`environment-build`**: Takes a recorded capture file (HAR or browser scenario Evidence JSON) and constructs a complete, offline bundle directory in a single step [docs/agent-environments.md:54-68](). It inspects the capture, projects the environment manifest view, authenticates artifacts, initializes the startup state, and writes the bundle folder.
- **`environment-serve`**: Starts an MCP server using an environment manifest [docs/agent-environments.md:15-23](). By default, it derives state from the capture at startup, handling read tools from memory and validating write operations against confirmed capture effects, or falling back to `--replay-only` mode.
- **`environment-export`**: Exports an environment manifest and evidence bundle into a portable folder structure suitable for agent frameworks (`agent-env`) [docs/agent-environments.md:23]().

The following diagram bridges the high-level natural language CLI concepts to their underlying implementation files and routines:

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Build Environment Bundle"] --> B["Serve MCP Environment"]
        B --> C["Export Environment Folder"]
    end

    subgraph "Code Entity Space"
        D["rea environment-build" --> E["src/application/environment/environmentStateStore.ts"]]
        F["rea environment-serve" --> G["src/server/environment/environmentDataPlane.ts"]]
        H["rea environment-export" --> I["src/application/environment/environmentTools.ts"]]
    end

    A -.-> D
    B -.-> F
    C -.-> H
```

Sources: `docs/agent-environments.md:10-30`, `src/application/environment/environmentStateStore.ts:1-50`, `src/server/environment/environmentDataPlane.ts:1-40`

---

## 2. Environment State Store and Persistence Documents

The environment state store manages the lifecycle of retained environment state documents and evidence associations [src/application/environment/environmentStateStore.ts](). It evaluates recorded responses to build an in-memory mutable representation of resources (collections, entities, and singleton documents) that persist across tool calls within an agent session.

State documents are bound to specific request paths and tool definitions. When a tool is invoked via the MCP server, the store intercepts the query parameters, maps them to the underlying entity collections, and returns responses formatted according to the captured schema structure.

Sources: `src/application/environment/environmentStateStore.ts:1-60`

---

## 3. State Views, Schema, and Query Parameters

State views dictate how entity collections are queried, filtered, sorted, and paginated by agents. Defined in `src/domain/analysisView/environmentStateView.ts`, the schema enforces strict validation via `environmentStateViewRequestSchema` [src/domain/analysisView/environmentStateView.ts:15-20]().

Query parameters handled by list views are classified into distinct roles:
- **`filter`**: Matches entities whose fields equal a given text value, or whose array field contains an identifier/slug [src/domain/analysisView/environmentStateView.ts:22-30]().
- **`search`**: Performs case-insensitive Unicode simple substring matching across designated string fields [src/domain/analysisView/environmentStateView.ts:31-38]().
- **`sort` & `direction`**: Orders results by named fields (ascending or descending) [src/domain/analysisView/environmentStateView.ts:39-46]().
- **`limit` & `offset` / `page`**: Handles pagination slicing [src/domain/analysisView/environmentStateView.ts:47-61]().

```mermaid
graph TD
    V["environmentStateViewRequestSchema"] --> L["List Query Parameters"]
    L --> F["filter role"]
    L --> S["search role"]
    L --> O["sort and direction"]
    L --> P["limit and offset"]
    
    V --> I["Item View Shape"]
    I --> D["deleted_flag handling"]
```

Sources: `src/domain/analysisView/environmentStateView.ts:15-170`

---

## 4. EnvironmentStateExtraction, State Rules, and Timeline Extraction

The `EnvironmentStateExtraction` module and its rules engine (`src/domain/analysisView/environmentStateRules.ts`) process recorded transport exchanges to deduce entity models. Extraction analyzes request sequences ordered by timeline coordinates (`StateTimeline`), which can be based on recorded start times or strict sequential record order [src/domain/analysisView/environmentStateRules.ts:19-24]().

`StateRecordFacts` captures essential metadata for each primary-origin record, including HTTP method, path, query strings, status codes, and execution timings [src/domain/analysisView/environmentStateRules.ts:23-36](). Bodies are parsed under strict byte limitations (`STATE_BODY_LIMIT_BYTES` = 256 KB) to prevent resource exhaustion [src/domain/analysisView/environmentStateRules.ts:91-92]().

The bridge between extraction logic and codebase modules is illustrated below:

```mermaid
graph TD
    subgraph "Capture Analysis Flow"
        H["HAR / Browser Capture"] --> R["StateRecordFacts (environmentStateRules.ts)"]
        R --> E["EnvironmentStateExtraction.ts"]
    end

    subgraph "State Generation"
        E --> S["StateEntity & StateType Collections"]
        S --> V["environmentStateView.ts"]
    end
```

Sources: `src/domain/analysisView/environmentStateRules.ts:1-93`, `src/domain/analysisView/EnvironmentStateExtraction.ts:1-50`

---

## 5. Write Rules, Gates, and Simulation

To handle write operations (such as `POST`, `PUT`, `DELETE`), REA uses write rules, effect evaluators, and validation gates located in `src/domain/analysisView/environmentStateWriteRules.ts`, `environmentStateGate.ts`, and `environmentStateWriteEffects.ts`.

When an agent attempts a write tool call:
1. **Simulation**: `EnvironmentStateWriteSimulation` projects how the state store would change if the write is applied [src/domain/analysisView/EnvironmentStateWriteSimulation.ts]().
2. **Write Gates**: `environmentStateGate.ts` checks whether the write effect was confirmed during the original recording session or if it is classified as unconfirmed/withheld [docs/agent-environments.md:144-148]().
3. **Application**: Confirmed writes update the simulated state store, allowing subsequent read tools to reflect the mutation.

Sources: `src/domain/analysisView/environmentStateWriteRules.ts:1-40`, `src/domain/analysisView/environmentStateGate.ts:1-30`, `src/domain/analysisView/EnvironmentStateWriteSimulation.ts:1-30`, `docs/agent-environments.md:136-150`

---

## 6. Desktop App Task Environments

REA extends environment state execution to native desktop app runtimes via `src/desktop` and task environment readers (`src/domain/desktop/appTaskReaders.ts`). These modules parse background task configurations, IPC channels, and local state bundles from desktop target platforms (such as Electron main/renderer boundaries or native application task containers).

Task readers load execution profiles, validate task reader admission rules, and translate host process interactions into structured task evidence, allowing coding agents to query desktop workflow parameters and inspect task output states through `desktopApplicationView.ts`.

The following diagram bridges the desktop natural language concepts to their concrete code entities:

```mermaid
graph TD
    subgraph "Natural Language Space"
        DA["Desktop Task Extraction"] --> TR["Task Admission Rules"]
        TR --> DV["Desktop Application View"]
    end

    subgraph "Code Entity Space"
        DA --> A["src/domain/desktop/appTaskReaders.ts"]
        TR --> B["src/domain/desktop/desktopTaskAdmission.ts"]
        DV --> C["src/domain/analysisView/desktopApplicationView.ts"]
    end

    A -.-> DA
    B -.-> TR
    C -.-> DV
```

Sources: `src/domain/desktop/appTaskReaders.ts:1-60`, `src/domain/analysisView/desktopApplicationView.ts:1-50`

---

# Page: Evidence, Investigation and Reconstruction

# Evidence, Investigation and Reconstruction

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/agent-environments/state-writes/spec.md](docs/specs/agent-environments/state-writes/spec.md)
- [src/application/environment/environmentBuild.test.ts](src/application/environment/environmentBuild.test.ts)
- [src/application/environment/environmentState.test.ts](src/application/environment/environmentState.test.ts)
- [src/application/environment/environmentStateDocument.ts](src/application/environment/environmentStateDocument.ts)
- [src/application/environment/environmentStateStore.ts](src/application/environment/environmentStateStore.ts)
- [src/application/environment/environmentStateWriteRefusals.test.ts](src/application/environment/environmentStateWriteRefusals.test.ts)
- [src/application/environment/environmentToolAnswer.ts](src/application/environment/environmentToolAnswer.ts)
- [src/domain/analysisSnapshot.test.ts](src/domain/analysisSnapshot.test.ts)
- [src/domain/analysisSnapshot.ts](src/domain/analysisSnapshot.ts)
- [src/domain/analysisView/environmentStateWriteDocument.ts](src/domain/analysisView/environmentStateWriteDocument.ts)
- [src/domain/analysisView/environmentStateWrites.ts](src/domain/analysisView/environmentStateWrites.ts)
- [src/domain/evidence.test.ts](src/domain/evidence.test.ts)
- [src/domain/evidence.ts](src/domain/evidence.ts)
- [src/domain/evidenceSubject.test.ts](src/domain/evidenceSubject.test.ts)
- [src/domain/evidenceSubject.ts](src/domain/evidenceSubject.ts)
- [src/domain/jsonSerialization.test.ts](src/domain/jsonSerialization.test.ts)
- [src/domain/jsonSerialization.ts](src/domain/jsonSerialization.ts)
- [src/domain/jsonValue.test.ts](src/domain/jsonValue.test.ts)
- [src/domain/jsonValue.ts](src/domain/jsonValue.ts)
- [tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts](tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts)
- [tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts](tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts)
- [tests/boundary/mcp/evidenceBundleInline.test.ts](tests/boundary/mcp/evidenceBundleInline.test.ts)
- [tests/fixtures/composedWorkflowEvidence.ts](tests/fixtures/composedWorkflowEvidence.ts)

</details>



This section provides a high-level overview of REA's epistemic model, which underpins how REA collects, stores, and reasons about information across analysis workflows. It covers the core concepts of immutable evidence records, unknown evidence management, obligation ledgers, and the mechanisms for verifying reconstructions and evaluating coverage. Detailed technical specifications for each topic are provided in the linked child pages.

## Evidence Model and Ledger

REA operates on a foundation of immutable evidence records. Each record captures a specific observation or derived fact about a binary target, including its provenance, parameters, and normalized results [src/domain/evidence.ts:1-20](). These records are stored and managed by an evidence ledger (`EvidenceLedger`), which ensures ledger integrity, deduplication, and atomic import of `EvidenceBundle` instances via `createImmutableEvidenceBundle` [src/domain/evidenceBundle.ts:81-100](), [src/application/investigation/EvidenceLedger.ts:66-114](). The system also tracks residual unknown evidence (`ResidualUnknown`) representing gaps in understanding or contradictions that require further investigation. Evidence bundles can be exported, imported, and compared across sessions.

For details, see [Evidence Model and Ledger](#7.1).

Sources:
- [src/domain/evidence.ts:1-20]()
- [src/domain/evidenceBundle.ts:81-100]()
- [src/application/investigation/EvidenceLedger.ts:66-114]()

## Reconstruction Verification and Obligations

REA provides tools to verify the accuracy and completeness of a reconstruction—a synthesized model or understanding of a binary's behavior or structure. This involves comparing observed execution behavior (such as process captures) with static analysis results, and evaluating correlation metrics via `verifyReconstruction` [src/domain/reconstructionVerification.ts:49-113](). The system tracks changed behavior via `findChangedBehavior` [src/domain/changedBehavior.ts:127-190]() to highlight differences between versions or observed states, correlating static hypotheses with runtime realities. Furthermore, application-layer reconstruction obligation ledgers govern required claims, ownership, and proof applicability.

For details, see [Reconstruction Verification and Obligations](#7.2).

Sources:
- [src/domain/reconstructionVerification.ts:49-113]()
- [src/domain/changedBehavior.ts:127-190]()

## Process Capture and Ownership

The process capture subsystem observes dynamic binary behavior, recording detailed process execution telemetry including filesystem interactions, network traffic, and inter-process communication. REA maintains process ownership and command identity during captures. Filesystem snapshots record state before and after execution to enable precise comparisons. The subsystem handles cancellation and lifecycle management, including Windows owned processes and native addons.

For details, see [Process Capture and Ownership](#7.3).

Sources:
- [src/domain/evidenceBundle.ts:142-150]()

### Epistemic Model Overview

REA's epistemic model bridges high-level analysis concepts in Natural Language Space to concrete functions and classes in Code Entity Space.

```mermaid
graph TD
    subgraph "Natural Language Space"
        A["Evidence Records"]
        B["Unknowns"]
        C["Obligation Ledger"]
        D["Reconstruction Verification"]
        E["Changed Behavior"]
        F["Static/Runtime Correlation"]
        G["Process Capture"]
    end

    subgraph "Code Entity Space"
        H[/"Evidence" <br/> `src/domain/evidence.ts` /]
        I[/"EvidenceBundle" <br/> `src/domain/evidenceBundle.ts` /]
        J[/"ResidualUnknown" <br/> `src/domain/residualUnknown.ts` /]
        K[/"verifyReconstruction" <br/> `src/domain/reconstructionVerification.ts` /]
        L[/"findChangedBehavior" <br/> `src/domain/changedBehavior.ts` /]
        M[/"EvidenceLedger" <br/> `src/application/investigation/EvidenceLedger.ts` /]
    end

    A --> H
    B --> J
    C --> M
    D --> K
    E --> L
    F --> H
    G --> H

    H -- "bundled in" --> I
    J -- "referenced by" --> I
    K -- "uses" --> I
    K -- "uses" --> J
    L -- "uses" --> H
    M -- "manages" --> H
```

Sources:
- [src/domain/evidence.ts:1-20]()
- [src/domain/evidenceBundle.ts:45-55]()
- [src/domain/reconstructionVerification.ts:49-113]()
- [src/domain/changedBehavior.ts:127-190]()
- [src/application/investigation/EvidenceLedger.ts:66-114]()

### Evidence Flow and Unknown Management

The lifecycle of evidence, bundles, and obligation evaluation flows from collection to validation and ledger synthesis, bridging abstract analysis state to concrete codebase routines.

```mermaid
graph TD
    subgraph "Evidence Collection Space"
        A_NL["Raw Observations / Derived Facts"]
        B_CE["createEvidence() <br/> `src/domain/evidence.ts`"]
        C_E["Evidence Record"]
    end

    subgraph "Ledger and Bundle Space"
        D_EB["createImmutableEvidenceBundle() <br/> `src/domain/evidenceBundle.ts`"]
        F_EB["EvidenceBundle"]
        I_EL["EvidenceLedger.record() <br/> `src/application/investigation/EvidenceLedger.ts`"]
    end

    subgraph "Verification Space"
        G_CB["findChangedBehavior() <br/> `src/domain/changedBehavior.ts`"]
        H_RV["verifyReconstruction() <br/> `src/domain/reconstructionVerification.ts`"]
    end

    A_NL --> B_CE
    B_CE --> C_E
    C_E --> D_EB
    D_EB --> F_EB

    C_E -- "input to" --> G_CB
    C_E -- "added to" --> I_EL
    F_EB -- "input to" --> H_RV
```

Sources:
- [src/domain/evidence.ts:1-20]()
- [src/domain/evidenceBundle.ts:81-100]()
- [src/domain/evidenceBundle.ts:161-164]()
- [src/domain/changedBehavior.ts:127-190]()
- [src/domain/reconstructionVerification.ts:49-113]()
- [src/application/investigation/EvidenceLedger.ts:92-114]()

---

# Page: Evidence Model and Ledger

# Evidence Model and Ledger

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [docs/specs/agent-environments/state-writes/spec.md](docs/specs/agent-environments/state-writes/spec.md)
- [src/application/EvidenceBundleCommands.ts](src/application/EvidenceBundleCommands.ts)
- [src/application/EvidenceBundleFiles.ts](src/application/EvidenceBundleFiles.ts)
- [src/application/JsonFiles.ts](src/application/JsonFiles.ts)
- [src/application/JsonInputFile.ts](src/application/JsonInputFile.ts)
- [src/application/environment/environmentBuild.test.ts](src/application/environment/environmentBuild.test.ts)
- [src/application/environment/environmentState.test.ts](src/application/environment/environmentState.test.ts)
- [src/application/environment/environmentStateDocument.ts](src/application/environment/environmentStateDocument.ts)
- [src/application/environment/environmentStateStore.ts](src/application/environment/environmentStateStore.ts)
- [src/application/environment/environmentStateWriteRefusals.test.ts](src/application/environment/environmentStateWriteRefusals.test.ts)
- [src/application/environment/environmentToolAnswer.ts](src/application/environment/environmentToolAnswer.ts)
- [src/application/investigation/EvidenceLedger.residualUnknown.test.ts](src/application/investigation/EvidenceLedger.residualUnknown.test.ts)
- [src/application/investigation/EvidenceLedger.test.ts](src/application/investigation/EvidenceLedger.test.ts)
- [src/application/investigation/EvidenceLedger.ts](src/application/investigation/EvidenceLedger.ts)
- [src/application/investigation/InvestigationEvidence.test.ts](src/application/investigation/InvestigationEvidence.test.ts)
- [src/application/investigation/InvestigationEvidence.ts](src/application/investigation/InvestigationEvidence.ts)
- [src/application/investigation/InvestigationRecordPort.ts](src/application/investigation/InvestigationRecordPort.ts)
- [src/application/investigation/InvestigationRecords.test.ts](src/application/investigation/InvestigationRecords.test.ts)
- [src/application/investigation/InvestigationRecords.ts](src/application/investigation/InvestigationRecords.ts)
- [src/application/investigation/UnknownEvidence.ts](src/application/investigation/UnknownEvidence.ts)
- [src/cli/analysisEvidenceDelivery.ts](src/cli/analysisEvidenceDelivery.ts)
- [src/domain/analysisSnapshot.test.ts](src/domain/analysisSnapshot.test.ts)
- [src/domain/analysisSnapshot.ts](src/domain/analysisSnapshot.ts)
- [src/domain/analysisView/environmentStateWriteDocument.ts](src/domain/analysisView/environmentStateWriteDocument.ts)
- [src/domain/analysisView/environmentStateWrites.ts](src/domain/analysisView/environmentStateWrites.ts)
- [src/domain/evidence.test.ts](src/domain/evidence.test.ts)
- [src/domain/evidence.ts](src/domain/evidence.ts)
- [src/domain/evidenceBundle.test.ts](src/domain/evidenceBundle.test.ts)
- [src/domain/evidenceBundle.ts](src/domain/evidenceBundle.ts)
- [src/domain/evidenceSubject.test.ts](src/domain/evidenceSubject.test.ts)
- [src/domain/evidenceSubject.ts](src/domain/evidenceSubject.ts)
- [src/domain/jsonSerialization.test.ts](src/domain/jsonSerialization.test.ts)
- [src/domain/jsonSerialization.ts](src/domain/jsonSerialization.ts)
- [src/domain/jsonValue.test.ts](src/domain/jsonValue.test.ts)
- [src/domain/jsonValue.ts](src/domain/jsonValue.ts)
- [src/server/registerSessionRecordTools.ts](src/server/registerSessionRecordTools.ts)
- [tests/acceptance/derivedEvidenceReplay.test.ts](tests/acceptance/derivedEvidenceReplay.test.ts)
- [tests/boundary/filesystem/analysisSnapshotInput.test.ts](tests/boundary/filesystem/analysisSnapshotInput.test.ts)
- [tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts](tests/boundary/filesystem/composedWorkflowEvidenceLinks.test.ts)
- [tests/boundary/filesystem/evidenceBundleFiles.test.ts](tests/boundary/filesystem/evidenceBundleFiles.test.ts)
- [tests/boundary/filesystem/jsonStreamCancellation.test.ts](tests/boundary/filesystem/jsonStreamCancellation.test.ts)
- [tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts](tests/boundary/mcp/composedWorkflowEvidenceLinksMcp.test.ts)
- [tests/boundary/mcp/evidenceBundleInline.test.ts](tests/boundary/mcp/evidenceBundleInline.test.ts)
- [tests/boundary/mcp/evidenceImportCancellation.test.ts](tests/boundary/mcp/evidenceImportCancellation.test.ts)
- [tests/boundary/mcp/evidenceImportLifecycle.test.ts](tests/boundary/mcp/evidenceImportLifecycle.test.ts)
- [tests/boundary/mcp/investigationEvidenceReferencesMcp.test.ts](tests/boundary/mcp/investigationEvidenceReferencesMcp.test.ts)
- [tests/boundary/mcp/serverUnknownsMcp.test.ts](tests/boundary/mcp/serverUnknownsMcp.test.ts)
- [tests/composition/analysis-sessions/investigationRecords.test.ts](tests/composition/analysis-sessions/investigationRecords.test.ts)
- [tests/fixtures/composedWorkflowEvidence.ts](tests/fixtures/composedWorkflowEvidence.ts)
- [tests/process-global/bundleComparisonFailures.test.ts](tests/process-global/bundleComparisonFailures.test.ts)
- [tests/process-global/managedBundleReadGuards.test.ts](tests/process-global/managedBundleReadGuards.test.ts)

</details>



This page documents the **Evidence Model and Ledger** subsystem of REA (Reverse Engineer Anything). It covers the **evidence schema and provenance**, the **ledgers managing evidence and unknowns**, **investigation records**, **handling of unknown evidence**, **evidence bundle files**, and the **import/export/compare workflow for evidence bundles**. The intent is to explain how evidence is modeled, structured, and managed, including data flows and relevant classes and functions.

---

## Purpose and Scope

The Evidence subsystem forms REA's epistemic foundation. It provides a deterministic, provider-neutral model for recording, verifying, querying, and serializing analysis findings. By anchoring all operations in immutable Evidence records and tracking open questions via Residual Unknowns, REA enables reliable cross-provider comparison, reproducible investigation traces, and portable evidence bundles.

Sources:
- `src/domain/evidence.ts:1-210`
- `src/application/investigation/EvidenceLedger.ts:1-120`

---

## 7.1.1 Evidence Model: Schema and Semantics

### Purpose and Overview

In REA, *Evidence* represents an immutable record of a public observation or assertion about an artifact or binary target, produced by an analysis provider. Such observations cover static binary analysis results, runtime traces, and provenance data.

Evidence records are strict, provider-neutral JSON envelopes with standardized fields and semantic identification. They include:
- **Static metadata**: provider identity (`providerSchema`), artifact subject (`subjectSchema`), predicate, and source environment `[src/domain/evidence.ts:40-156]()`.
- **Observation results**: raw and normalized results of an operation, along with parameters `[src/domain/evidence.ts:146-153]()`.
- **Provenance and confidence**: authority (`evidenceAuthoritySchema`), confidence level, and limitations `[src/domain/evidence.ts:124-157]()`.
- **Source location(s)**: optional references to addresses, file offsets, or paths (`evidenceLocationSchema`) `[src/domain/evidence.ts:104-121]()`.
- **Cross-references**: links to related evidence by ID (`evidence_links`) `[src/domain/evidence.ts:160]()`.

### Core Evidence Schema

Implemented in `src/domain/evidence.ts`, the core schema uses [zod](https://github.com/colinhacks/zod) for validation. Primary schemas include:
- `providerSchema`: identity of the analysis provider with ID, name, and version `[src/domain/evidence.ts:40-44]()`.
- `subjectSchema`: the artifact subject, including digest (`sha256`), format, architecture, and local path `[src/domain/evidence.ts:79-101]()`.
- `evidenceLocationSchema`: discriminated union type specifying locations of evidence within artifacts `[src/domain/evidence.ts:104-121]()`.
- `evidenceAuthoritySchema`: enumerates levels of trust (`shipped-artifact`, `controlled-replay`, `historical-reference`, `external-service`, `analyst-inference`) `[src/domain/evidence.ts:124-130]()`.
- `executionEnvironmentSchema`: the environment where observation was made (platform, isolation level) `[src/domain/evidence.ts:132-137]()`.

The `evidenceBaseSchema` (`[src/domain/evidence.ts:139-162]()`) defines fields such as `evidence_id`, `subject`, `provider`, `predicate_type`, `operation`, `parameters`, `raw_result`, `normalized_result`, `confidence`, `authority`, `environment`, `limitations`, `relationship_coverage`, `locations`, and `evidence_links`.

### Evidence Identity and Projection

Each evidence’s semantic identity (`evidence_id`) is a cryptographic digest derived from the normalized projection of its immutable components, including provider, subject digest, operation, parameters, and results. This makes the `evidence_id` a content-addressed reference for deduplication.

The function `parseEvidence()` parses and validates an Evidence record and enforces identity consistency via semantic projection (`[src/domain/evidence.ts:171-181]()`, `[src/domain/evidence.ts:191-203]()`).

Sources:
- `src/domain/evidence.ts:40-210`

---

## 7.1.2 Residual Unknowns: Handling Incomplete Knowledge

REA supports the notion of *Residual Unknowns*, which represent open questions or unknown facts in the investigation. These unknowns evolve over time and are linked to evidence via mutation evidence records tracking their state history (`[src/domain/residualUnknown.ts]()`).

The `ResidualUnknown` domain entity includes:
- `unknown_id`: stable unique ID derived cryptographically from the unknown’s question and context.
- `revision`: a positive integer representing the version of a particular unknown.
- `status`: enumeration tracking investigation progress (e.g., `open`, `investigating`, `resolved`).
- Lists of supporting, contradicting, and mutation evidence IDs that provide or challenge the unknown.
- Relationships linking unknowns transitively (e.g., depends-on).

Sources:
- `src/domain/residualUnknown.ts`
- `src/application/investigation/EvidenceLedger.ts:59-60`

---

## 7.1.3 Evidence Bundles: Grouping and Canonicalization

### Structure

The *EvidenceBundle* aggregates arrays of artifacts, providers, environments, scenarios, captures, unknowns, and records. This structure is defined and validated by `evidenceBundleSchema` (`[src/domain/evidenceBundle.ts:45-53]()`).

### Creation and Projection

The function `createEvidenceBundle(records, unknowns)` produces a deterministic canonical form (`[src/domain/evidenceBundle.ts:103-158]()`):
- Records are sorted by evidence ID using unicode code point ordering.
- Artifacts, providers, and environments are de-duplicated and sorted.
- Unknowns are sorted by their IDs and revisions.

There is also `evidenceBundleForTarget(bundle, sha256)` to restrict a bundle to a specific artifact identified by `sha256` (`[src/domain/evidenceBundle.ts:161-164]()`).

### Validation

`parseImmutableEvidenceBundle` and bundle validation helpers enforce unique record IDs, consistent unknown graphs, and canonical JSON ordering (`[src/domain/evidenceBundle.ts:59-100]()`, `[src/application/EvidenceBundleFiles.ts:32-34]()`).

Sources:
- `src/domain/evidenceBundle.ts:45-164`
- `src/application/EvidenceBundleFiles.ts:32-34`

---

## 7.1.4 EvidenceLedger: Managing Records and Unknowns

### Overview

`EvidenceLedger` manages a session-owned, in-memory set of immutable evidence records and unknown revisions (`[src/application/investigation/EvidenceLedger.ts]()`).

Key responsibilities:
- **Idempotent recording of evidence:** Rejects conflicting records with the same evidence ID.
- **Atomic import of evidence bundles:** Validates and merges records and unknowns, rejecting partial or conflicting merges.
- **Unknown registry handling:** Manages residual unknowns, revisions, and dependencies.
- **Consistency and integrity enforcement:** Uses cryptographic canonicalization to detect conflicts.

### Core Methods

- `record(input: Evidence)`: Adds a single evidence record, verifying its integrity and handling collisions.
- `import(input: unknown)`: Imports a full evidence bundle atomically.
- `export()`: Exports current ledger state as an `EvidenceBundle` object.

Sources:
- `src/application/investigation/EvidenceLedger.ts:1-150`

---

## 7.1.5 Evidence Bundle File Handling and MCP Integration

REA supports importing, exporting, and snapshotting evidence bundles via filesystem helpers and MCP tool registrations:

- `readEvidenceBundle()` and `readImmutableEvidenceBundle()` read and validate evidence bundles from disk (`[src/application/EvidenceBundleFiles.ts:32-34]()`).
- `writeEvidenceBundle()` atomically serializes deterministic evidence JSON (`[src/application/EvidenceBundleFiles.ts:35-36]()`).
- MCP tools `export_evidence_bundle`, `import_evidence_bundle`, and `get_evidence_bundle` are registered in tool definitions (`[src/server/registerSessionRecordTools.ts:36-42]()`) and executed via `exportEvidenceBundleCommand` and `importEvidenceBundleCommand` (`[src/application/EvidenceBundleCommands.ts:44-104]()`).

Sources:
- `src/application/EvidenceBundleFiles.ts:30-40`
- `src/server/registerSessionRecordTools.ts:36-42`
- `src/application/EvidenceBundleCommands.ts:44-104`

---

## 7.1.6 Data Flow and Architecture

Diagram: Evidence Subsystem Architecture and File I/O Flow
```mermaid
graph TD
  subgraph Natural_Language_Space["Natural Language Space"]
    NL1["EvidenceRecord"]
    NL2["EvidenceLedgerStore"]
    NL3["EvidenceBundleFile"]
  end

  subgraph Code_Entity_Space["Code Entity Space"]
    CE1["EvidenceLedger:src/application/investigation/EvidenceLedger.ts"]
    CE2["EvidenceBundleFiles:src/application/EvidenceBundleFiles.ts"]
    CE3["SessionRecordTools:src/server/registerSessionRecordTools.ts"]
  end

  NL1 --> CE3
  NL2 --> CE1
  NL3 --> CE2
  CE3 --> CE1
  CE1 --> CE2
```
Sources:
- `src/application/investigation/EvidenceLedger.ts:1-120`
- `src/application/EvidenceBundleFiles.ts:1-50`
- `src/server/registerSessionRecordTools.ts:36-42`

Diagram: Ledger Class and Component Interactions Bridging Domains
```mermaid
graph TD
  subgraph Natural_Language_Space["Natural Language Space"]
    NL_Session["SessionEvidenceManagement"]
    NL_Storage["BundleFilePersistence"]
  end

  subgraph Code_Entity_Space["Code Entity Space"]
    CE_Ledger["EvidenceLedger:src/application/investigation/EvidenceLedger.ts"]
    CE_Files["EvidenceBundleFiles:src/application/EvidenceBundleFiles.ts"]
    CE_Commands["EvidenceBundleCommands:src/application/EvidenceBundleCommands.ts"]
  end

  NL_Session --> CE_Commands
  NL_Storage --> CE_Files
  CE_Commands --> CE_Ledger
  CE_Ledger --> CE_Files
```
Sources:
- `src/application/investigation/EvidenceLedger.ts:1-120`
- `src/application/EvidenceBundleFiles.ts:1-50`
- `src/application/EvidenceBundleCommands.ts:44-104`

---

## 7.1.7 Limitations and Provenance Considerations

- Evidence is **immutable** once recorded, enforcing content-addressed reproducibility.
- Conflicting records with the same ID are rejected to preserve consistency.
- Unknowns require tracking mutation evidence to evolve states safely.
- Bundles are validated in entirety before import to preserve ledger atomicity.
- Artifacts and providers are stored as detached manifests to minimize state bloat.
- Evidence relies on canonical JSON serialization for identity (`[src/domain/canonicalDigest.ts]()`).

Sources:
- `src/application/investigation/EvidenceLedger.ts:50-100`
- `src/domain/canonicalDigest.ts:1-50`

---

# Page: Reconstruction Verification and Obligations

# Reconstruction Verification and Obligations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/application/ReconstructionObligationAuthority.ts](src/application/ReconstructionObligationAuthority.ts)
- [src/application/ReconstructionObligationCandidates.semantic.test.ts](src/application/ReconstructionObligationCandidates.semantic.test.ts)
- [src/application/ReconstructionObligationCandidates.test.ts](src/application/ReconstructionObligationCandidates.test.ts)
- [src/application/ReconstructionObligationCandidates.ts](src/application/ReconstructionObligationCandidates.ts)
- [src/application/ReconstructionObligationLedger.authority.test.ts](src/application/ReconstructionObligationLedger.authority.test.ts)
- [src/application/ReconstructionObligationLedger.closure.test.ts](src/application/ReconstructionObligationLedger.closure.test.ts)
- [src/application/ReconstructionObligationLedger.fixture.ts](src/application/ReconstructionObligationLedger.fixture.ts)
- [src/application/ReconstructionObligationLedgerDiagnostics.ts](src/application/ReconstructionObligationLedgerDiagnostics.ts)
- [src/application/ReconstructionObligationLedgerEvaluation.ts](src/application/ReconstructionObligationLedgerEvaluation.ts)
- [src/application/ReconstructionObligationLedgerProjection.ts](src/application/ReconstructionObligationLedgerProjection.ts)
- [src/application/ReconstructionObligationLedgerService.ts](src/application/ReconstructionObligationLedgerService.ts)
- [src/application/ReconstructionObligationOriginalCases.ts](src/application/ReconstructionObligationOriginalCases.ts)
- [src/application/ReconstructionObligationPolicies.ts](src/application/ReconstructionObligationPolicies.ts)
- [src/contracts/investigationExamples.ts](src/contracts/investigationExamples.ts)
- [src/domain/analysisProfile.test.ts](src/domain/analysisProfile.test.ts)
- [src/domain/analysisProfile.ts](src/domain/analysisProfile.ts)
- [src/domain/canonicalOrdering.ts](src/domain/canonicalOrdering.ts)
- [src/domain/changedBehavior.test.ts](src/domain/changedBehavior.test.ts)
- [src/domain/changedBehavior.ts](src/domain/changedBehavior.ts)
- [src/domain/comparisonEvidenceIdentity.ts](src/domain/comparisonEvidenceIdentity.ts)
- [src/domain/comparisonSourceEvidence.ts](src/domain/comparisonSourceEvidence.ts)
- [src/domain/evidenceCompletionLedger.ts](src/domain/evidenceCompletionLedger.ts)
- [src/domain/native/functionCoordinateContext.ts](src/domain/native/functionCoordinateContext.ts)
- [src/domain/reconstructionObligationLedgerIntegrity.ts](src/domain/reconstructionObligationLedgerIntegrity.ts)
- [src/domain/reconstructionObligationLedgerSchemas.test.ts](src/domain/reconstructionObligationLedgerSchemas.test.ts)
- [src/domain/reconstructionObligationLedgerSchemas.ts](src/domain/reconstructionObligationLedgerSchemas.ts)
- [src/domain/reconstructionObligationProof.ts](src/domain/reconstructionObligationProof.ts)
- [src/domain/reconstructionUnknowns.test.ts](src/domain/reconstructionUnknowns.test.ts)
- [src/domain/reconstructionUnknowns.ts](src/domain/reconstructionUnknowns.ts)
- [src/domain/reconstructionVerification.test.ts](src/domain/reconstructionVerification.test.ts)
- [src/domain/reconstructionVerification.ts](src/domain/reconstructionVerification.ts)
- [src/domain/reconstructionVerificationSchemas.ts](src/domain/reconstructionVerificationSchemas.ts)
- [src/domain/residualUnknown.test.ts](src/domain/residualUnknown.test.ts)
- [src/domain/residualUnknown.ts](src/domain/residualUnknown.ts)
- [src/domain/staticRuntimeCorrelation.test.ts](src/domain/staticRuntimeCorrelation.test.ts)
- [src/domain/staticRuntimeCorrelation.ts](src/domain/staticRuntimeCorrelation.ts)
- [src/server/registerApplicationTools/obligationLedger.ts](src/server/registerApplicationTools/obligationLedger.ts)
- [tests/boundary/cli/reconstructionObligationLedgerCli.test.ts](tests/boundary/cli/reconstructionObligationLedgerCli.test.ts)
- [tests/boundary/filesystem/typedLintRules.test.ts](tests/boundary/filesystem/typedLintRules.test.ts)
- [tests/boundary/mcp/processEvidenceIdentityMcp.test.ts](tests/boundary/mcp/processEvidenceIdentityMcp.test.ts)
- [tests/boundary/mcp/reconstructionObligationLedgerMcp.test.ts](tests/boundary/mcp/reconstructionObligationLedgerMcp.test.ts)
- [tests/fixtures/reconstructionProofApplicability.ts](tests/fixtures/reconstructionProofApplicability.ts)

</details>



This page details REA's mechanisms for verifying the accuracy and completeness of reconstructed artifacts and behaviors. It covers how REA evaluates `verifyReconstruction` results, identifies `changedBehavior`, correlates static and runtime observations via `correlateStaticAndRuntime`, assesses reconstruction coverage evaluation, and manages the obligation ledger through authorities, policies, and projections.

## Reconstruction Verification

Reconstruction verification is the process of comparing a reconstructed artifact or behavior against a known good (original) version or a set of expectations. This is primarily handled by the `verifyReconstruction` function [src/domain/reconstructionVerification.ts:66-130]().

### Data Flow for `verifyReconstruction`

The `verifyReconstruction` function takes a specification input and a bundle input and processes them through an evidence-backed claim evaluation pipeline:
1. **Parse Specification**: The specification input is parsed into a schema via `reconstructionSpecificationSchema` [src/domain/reconstructionVerification.ts:70-78](). This schema defines a set of claims that need to be evaluated.
2. **Parse Evidence Bundle**: The bundle input is parsed into an `EvidenceBundle` via `readEvidenceBundle` [src/domain/reconstructionVerification.ts:80-84](). This bundle contains all the `Evidence` records and residual unknown entries relevant to the reconstruction.
3. **Index Records and Unknowns**: The `Evidence` records from the bundle are indexed by their `evidence_id` for quick lookup [src/domain/reconstructionVerification.ts:86-88](). Residual unknown entries are processed to identify heads using `reconstructionUnknownHeads` [src/domain/reconstructionVerification.ts:89]().
4. **Evaluate Claims**: Each claim in the specification is evaluated by the `evaluateClaim` function [src/domain/reconstructionVerification.ts:90-94]() and [src/domain/reconstructionVerification.ts:132-182]().
5. **Aggregate Results**: Results from each claim evaluation are aggregated to determine the overall status (`pass`, `fail`, `unknown`), and summaries are generated [src/domain/reconstructionVerification.ts:95-122]().
6. **Generate Probes**: Based on evaluation results and unresolved unknowns, recommended probes are generated using `reconstructionProbes` [src/domain/reconstructionVerification.ts:97]().
7. **Output**: A `ReconstructionVerificationResult` is returned, containing the overall status, summary, individual claim results, recommended probes, and limitations [src/domain/reconstructionVerification.ts:129]().

```mermaid
graph TD
    specificationInput["specificationInput"] --> safeParse["reconstructionSpecificationSchema.safeParse"]
    safeParse --> claims["Specification Claims"]
    bundleInput["bundleInput"] --> readBundle["readEvidenceBundle"]
    readBundle --> records["Evidence Records"]
    readBundle --> unknowns["Residual Unknowns"]
    records --> index["Index Records by ID"]
    unknowns --> heads["reconstructionUnknownHeads"]
    claims --> evaluate["evaluateClaim"]
    index --> evaluate
    heads --> evaluate
    evaluate --> claimResult["ClaimResult"]
    claimResult --> aggregate["Aggregate Results"]
    aggregate --> status["Overall Status"]
    aggregate --> summary["Summary"]
    aggregate --> probes["Recommended Probes"]
    aggregate --> links["Evidence Links"]
    status --> result["ReconstructionVerificationResult"]
    summary --> result
    probes --> result
    links --> result

    subgraph evaluateClaim_Details
        evaluate --> getComparison["getComparison Record"]
        getComparison --> validateIdentity["validateComparisonIdentity"]
        validateIdentity --> validateSides["compareSourceEvidenceSides"]
        validateSides --> validateSourceFacts["readValidatedSourceFacts"]
        validateSourceFacts --> observation["comparisonObservation"]
        observation --> coverage["sourceCallCoverage"]
        coverage --> blockers["authorityLimitations & Blockers"]
    end
```
Title: "verifyReconstruction Data Flow and Claim Evaluation"
Sources:
- [src/domain/reconstructionVerification.ts:66-130]()
- [src/domain/reconstructionVerification.ts:132-182]()
- [src/domain/reconstructionVerificationSchemas.js]()
- [src/domain/evidenceBundle.ts]()

## Changed Behavior

The `changedBehavior` analysis identifies and categorizes differences observed across various comparison evidence records, distinguishing between runtime observations and static analysis findings. The `findChangedBehavior` function [src/domain/changedBehavior.ts:128-191]() is the primary entry point.

### Data Flow for `findChangedBehavior`

1. **Input Parsing**: The input is parsed using an envelope check [src/domain/changedBehavior.ts:42-54]() and [src/domain/changedBehavior.ts:132-133](). This input contains an array of `Evidence` records representing comparisons (e.g., process capture comparison, artifact comparison, function comparison).
2. **Evidence Validation**: Each comparison `Evidence` record is parsed and validated via `parseComparisonEvidence` [src/domain/changedBehavior.ts:135-137]() and [src/domain/changedBehavior.ts:192-196](). This ensures the evidence matches expected operation types (`compare_process_captures`, `compare_artifacts`, `compare_functions`).
3. **Finding Generation**: For each validated evidence record, findings are extracted via `findingsFor` and sorted [src/domain/changedBehavior.ts:147](), categorized by scope and classification.
4. **Runtime Status Extraction**: Runtime statuses of process capture comparisons are extracted to determine overall behavior status [src/domain/changedBehavior.ts:148-156]().
5. **Aggregation and Summary**: Findings are aggregated into a summary counting observed changes, static candidates, contradictions, and unresolved items [src/domain/changedBehavior.ts:163-187]().
6. **Output**: A `ChangedBehaviorResult` is returned [src/domain/changedBehavior.ts:163-187]().

```mermaid
graph TD
    comparisonsInput["comparisonsInput"] --> safeParse["strictObject.safeParse"]
    safeParse --> comparisons["Array of Comparison Evidence"]
    comparisons --> parseEvidence["parseComparisonEvidence"]
    parseEvidence --> validated["Validated Evidence"]
    validated --> findings["findingsFor"]
    validated --> runtime["runtimeStatus"]
    findings --> items["Individual Findings"]
    runtime --> statuses["Runtime Statuses"]
    items --> aggregate["Aggregate Findings"]
    statuses --> behaviorStatus["behaviorStatus"]
    aggregate --> summary["Summary"]
    behaviorStatus --> overallStatus["Overall Behavior Status"]
    summary --> result["ChangedBehaviorResult"]
    overallStatus --> result
    items --> result
```
Title: "findChangedBehavior Analysis Pipeline"
Sources:
- [src/domain/changedBehavior.ts:33-35]()
- [src/domain/changedBehavior.ts:128-191]()
- [src/domain/changedBehavior.ts:192-196]()

## Static/Runtime Correlation

The `staticRuntimeCorrelation` module allows analysts to explicitly define and evaluate hypotheses about how static code changes correlate with observed runtime behavior changes via `correlateStaticAndRuntime` [src/domain/staticRuntimeCorrelation.ts:152-195]().

### Data Flow for `correlateStaticAndRuntime`
1. **Input Parsing**: The input is parsed using static runtime correlation schemas (`staticRuntimeCorrelationEnvelopeSchema`), which expect arrays of static comparisons, runtime comparisons, and mapping hypotheses [src/domain/staticRuntimeCorrelation.ts:155-162]().
2. **Evidence Validation**: Static and runtime comparisons are parsed via `parseStatic` and `parseRuntime`, and uniqueness of evidence IDs is asserted [src/domain/staticRuntimeCorrelation.ts:163-180]().
3. **Correlation Evaluation**: Each mapping hypothesis is evaluated via `correlate` to determine the observed pattern and classify whether the hypothesis is supported, contradicted, or unresolved [src/domain/staticRuntimeCorrelation.ts:183-185]().
4. **Aggregation**: Individual correlation results are summarized into an overall status (`correlated`, `contradicted`, `unknown`, `truncated`).

Sources:
- [src/domain/staticRuntimeCorrelation.ts:1-195]()

## Reconstruction Coverage Evaluation

Reconstruction coverage evaluation assesses how well the current set of evidence and claims fulfills a defined reconstruction boundary. This is handled by the `evaluateReconstructionObligationLedger` function [src/application/ReconstructionObligationLedgerEvaluation.ts:55-116]().

### Data Flow for `evaluateReconstructionObligationLedger`
1. **Input Context**: Takes candidates, an `EvidenceBundle`, a manifest (explicit bindings and contradictions), and generation limitations [src/application/ReconstructionObligationLedgerEvaluation.ts:55-65]().
2. **Evaluation Context Creation**: Indexes candidates, evidence, manifest bindings, and contradictions for fast lookup via `createEvaluationContext` [src/application/ReconstructionObligationLedgerEvaluation.ts:71]() and [src/application/ReconstructionObligationLedgerEvaluation.ts:118-135]().
3. **Orphan Detection**: Identifies obligation IDs in the manifest that lack corresponding candidate definitions via `findOrphanManifestIds` [src/application/ReconstructionObligationLedgerEvaluation.ts:70]() and [src/application/ReconstructionObligationLedgerEvaluation.ts:137-156]().
4. **Obligation Evaluation**: Evaluates each candidate obligation against manifest bindings, contradictions, proof authorities, and original authority checks via `evaluateObligation` [src/application/ReconstructionObligationLedgerEvaluation.ts:73]().
5. **Graph Construction**: Builds ownership and dependency graphs across the obligations via `reconstructionObligationOwnershipGraph` and `reconstructionObligationDependencyGraph` [src/application/ReconstructionObligationLedgerEvaluation.ts:76-77]().
6. **Status and Digest**: Computes a closure digest and produces the final `ReconstructionObligationLedger` structure [src/application/ReconstructionObligationLedgerEvaluation.ts:96-115]().

```mermaid
graph TD
    candidatesInput["candidatesInput"] --> createContext["createEvaluationContext"]
    bundleInput["bundleInput"] --> createContext
    manifest["manifest"] --> createContext
    generationLimitations["generationLimitations"] --> createContext
    createContext --> evaluationContext["EvaluationContext"]
    evaluationContext --> findOrphans["findOrphanManifestIds"]
    findOrphans --> orphanIds["orphanManifestIds"]
    evaluationContext --> evaluateObligation["evaluateObligation"]
    evaluateObligation --> evaluatedObligation["Evaluated Obligation"]
    evaluatedObligation --> applyDiagnostics["applyDependencyDiagnostics"]
    applyDiagnostics --> obligationsWithDiagnostics["Obligations with Diagnostics"]
    obligationsWithDiagnostics --> ownershipGraph["reconstructionObligationOwnershipGraph"]
    obligationsWithDiagnostics --> dependencyGraph["reconstructionObligationDependencyGraph"]
    obligationsWithDiagnostics --> evidenceLinks["obligationLedgerEvidenceLinks"]
    obligationsWithDiagnostics --> summarize["summarizeReconstructionObligations"]
    obligationsWithDiagnostics --> ledgerStatus["reconstructionObligationLedgerStatus"]
    orphanIds --> ledgerLimitations["ledgerLimitations"]
    generationLimitations --> ledgerLimitations
    ledgerStatus --> status["Ledger Status"]
    ledgerLimitations --> status
    summarize --> summary["Summary"]
    evidenceLinks --> links["Evidence Links"]
    status --> ledger["ReconstructionObligationLedger"]
    summary --> ledger
    links --> ledger
    ownershipGraph --> ledger
    dependencyGraph --> ledger
```
Title: "evaluateReconstructionObligationLedger Processing Pipeline"
Sources:
- [src/application/ReconstructionObligationLedgerEvaluation.ts:55-116]()
- [src/application/ReconstructionObligationLedgerEvaluation.ts:118-135]()
- [src/application/ReconstructionObligationLedgerEvaluation.ts:137-156]()

## Obligation Ledger Authority, Policies, and Projection

The obligation ledger tracks the status of reconstruction obligations, ensuring that claims are backed by sufficient evidence and authority.

### Authority
The `ReconstructionObligationAuthority.ts` module defines how different levels of authority are established and verified:
* **Proof Authority**: `proofAuthoritySatisfies` determines if an actual proof level meets requirements [src/application/ReconstructionObligationAuthority.ts:25-26]().
* **Proof Evidence Parsing**: `parseReconstructionProofEvidence` checks if a given evidence record has the necessary confidence and schema to serve as proof [src/application/ReconstructionObligationAuthority.ts:22-23]().
* **Original Authority**: `evidenceSupportsOriginalAuthority` verifies if evidence observes the original artifact or behavior at the required static, runtime, or process boundary [src/application/ReconstructionObligationAuthority.ts:24-25]().

### Policies and Manifests
Policies govern how obligations are bound, contradicted, and diagnosed:
* **Manifest Bindings and Contradictions**: Explicitly declares bindings (linking an obligation to an owner) and contradictions via manifests processed by helper functions in diagnostic modules [src/application/ReconstructionObligationLedgerEvaluation.ts:133-134]().
* **Candidates**: `deriveReconstructionObligationCandidates` extracts conservative candidate requirements from application graphs and process captures [src/application/ReconstructionObligationCandidates.ts:38-59]().
* **Diagnostics**: Records issues during evaluation such as missing proofs or insufficient authority via diagnostic utilities [src/application/ReconstructionObligationLedgerEvaluation.ts:28-33]().

### Projection
Projection modules summarize and project the state of the obligation ledger:
* `obligationLedgerEvidenceLinks` collects all evidence IDs linked to obligations and manifest entries [src/application/ReconstructionObligationLedgerProjection.ts:1-24]().

Sources:
- [src/application/ReconstructionObligationAuthority.ts:22-26]()
- [src/application/ReconstructionObligationCandidates.ts:38-59]()
- [src/application/ReconstructionObligationLedgerEvaluation.ts:28-33]()
- [src/application/ReconstructionObligationLedgerEvaluation.ts:133-134]()
- [src/application/ReconstructionObligationLedgerProjection.ts:1-24]()

---

# Page: Process Capture and Ownership

# Process Capture and Ownership

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/process/ProcessRunTokenReader.swift](bridge/process/ProcessRunTokenReader.swift)
- [docs/guides/runtime/process-capture.md](docs/guides/runtime/process-capture.md)
- [native/windows/README.md](native/windows/README.md)
- [native/windows/src/addon.cc](native/windows/src/addon.cc)
- [native/windows/src/authority.hpp](native/windows/src/authority.hpp)
- [native/windows/src/filesystem.cc](native/windows/src/filesystem.cc)
- [native/windows/src/process.cc](native/windows/src/process.cc)
- [scripts/build-windows-native.mjs](scripts/build-windows-native.mjs)
- [scripts/lib/real-ghidra-socket-boundary.mjs](scripts/lib/real-ghidra-socket-boundary.mjs)
- [scripts/verify-windows-native-artifact.mjs](scripts/verify-windows-native-artifact.mjs)
- [scripts/verify-windows-native-inspection.mjs](scripts/verify-windows-native-inspection.mjs)
- [scripts/verify-windows-native.mjs](scripts/verify-windows-native.mjs)
- [src/application/DoctorRegistrationEnvironment.test.ts](src/application/DoctorRegistrationEnvironment.test.ts)
- [src/application/LinuxHopperPython.test.ts](src/application/LinuxHopperPython.test.ts)
- [src/application/LinuxHopperPython.ts](src/application/LinuxHopperPython.ts)
- [src/application/ProgressReporter.test.ts](src/application/ProgressReporter.test.ts)
- [src/domain/process/processCapture.comparison.test.ts](src/domain/process/processCapture.comparison.test.ts)
- [src/domain/process/processCapture.ts](src/domain/process/processCapture.ts)
- [src/domain/process/processCapture.validation.test.ts](src/domain/process/processCapture.validation.test.ts)
- [src/domain/process/processCaptureCoverage.ts](src/domain/process/processCaptureCoverage.ts)
- [src/domain/process/processCaptureValidation.ts](src/domain/process/processCaptureValidation.ts)
- [src/domain/process/processComparison.ts](src/domain/process/processComparison.ts)
- [src/domain/process/processScenario.test.ts](src/domain/process/processScenario.test.ts)
- [src/domain/process/processScenario.ts](src/domain/process/processScenario.ts)
- [src/ghidra/GhidraTransport.ts](src/ghidra/GhidraTransport.ts)
- [src/javascript/analysis/JavaScriptAnalysisSourceTransfer.test.ts](src/javascript/analysis/JavaScriptAnalysisSourceTransfer.test.ts)
- [src/javascript/analysis/JavaScriptAnalysisSourceTransfer.ts](src/javascript/analysis/JavaScriptAnalysisSourceTransfer.ts)
- [src/process/DarwinCompilationRetirement.test.ts](src/process/DarwinCompilationRetirement.test.ts)
- [src/process/DarwinProcessRunTokenReader.ts](src/process/DarwinProcessRunTokenReader.ts)
- [src/process/ExecFileOutput.test.ts](src/process/ExecFileOutput.test.ts)
- [src/process/ExecFileOutput.ts](src/process/ExecFileOutput.ts)
- [src/process/LinuxProcessStat.test.ts](src/process/LinuxProcessStat.test.ts)
- [src/process/LinuxProcessStat.ts](src/process/LinuxProcessStat.ts)
- [src/process/LinuxProcessStatus.test.ts](src/process/LinuxProcessStatus.test.ts)
- [src/process/LinuxProcessStatus.ts](src/process/LinuxProcessStatus.ts)
- [src/process/PrivateRuntimeRoot.ts](src/process/PrivateRuntimeRoot.ts)
- [src/process/ProcessOwnership.fixture.ts](src/process/ProcessOwnership.fixture.ts)
- [src/process/ProcessOwnership.identity.test.ts](src/process/ProcessOwnership.identity.test.ts)
- [src/process/ProcessOwnership.movedProbe.test.ts](src/process/ProcessOwnership.movedProbe.test.ts)
- [src/process/ProcessOwnership.nativeExit.test.ts](src/process/ProcessOwnership.nativeExit.test.ts)
- [src/process/ProcessOwnership.observation.test.ts](src/process/ProcessOwnership.observation.test.ts)
- [src/process/ProcessOwnership.part2.test.ts](src/process/ProcessOwnership.part2.test.ts)
- [src/process/ProcessOwnership.part3.test.ts](src/process/ProcessOwnership.part3.test.ts)
- [src/process/ProcessOwnership.procIdentity.test.ts](src/process/ProcessOwnership.procIdentity.test.ts)
- [src/process/ProcessOwnership.sweepExit.test.ts](src/process/ProcessOwnership.sweepExit.test.ts)
- [src/process/ProcessOwnership.test.ts](src/process/ProcessOwnership.test.ts)
- [src/process/ProcessOwnership.ts](src/process/ProcessOwnership.ts)
- [src/process/ProcessOwnership.validation.test.ts](src/process/ProcessOwnership.validation.test.ts)
- [src/process/ProcessOwnershipObservation.ts](src/process/ProcessOwnershipObservation.ts)
- [src/process/ProcessOwnershipProcessTree.ts](src/process/ProcessOwnershipProcessTree.ts)
- [src/process/capture/FilesystemCoverage.test.ts](src/process/capture/FilesystemCoverage.test.ts)
- [src/process/capture/FilesystemSnapshot.ts](src/process/capture/FilesystemSnapshot.ts)
- [src/process/capture/ProcessCaptureLifecycle.ts](src/process/capture/ProcessCaptureLifecycle.ts)
- [src/process/capture/ProcessCaptureObservation.test.ts](src/process/capture/ProcessCaptureObservation.test.ts)
- [src/process/capture/ProcessCaptureProgress.test.ts](src/process/capture/ProcessCaptureProgress.test.ts)
- [src/process/capture/ProcessCaptureProgress.ts](src/process/capture/ProcessCaptureProgress.ts)
- [src/process/capture/ProcessCaptureTerminalRetention.test.ts](src/process/capture/ProcessCaptureTerminalRetention.test.ts)
- [src/process/capture/ProcessFilesystemEffects.ts](src/process/capture/ProcessFilesystemEffects.ts)
- [src/process/capture/ProcessHarness.test.ts](src/process/capture/ProcessHarness.test.ts)
- [src/process/capture/ProcessHarness.ts](src/process/capture/ProcessHarness.ts)
- [src/process/capture/ProcessNormalization.test.ts](src/process/capture/ProcessNormalization.test.ts)
- [src/process/capture/ProcessNormalization.ts](src/process/capture/ProcessNormalization.ts)
- [src/process/capture/ProcessScenarioRuntimeValidation.test.ts](src/process/capture/ProcessScenarioRuntimeValidation.test.ts)
- [src/process/capture/ProcessScenarioRuntimeValidation.ts](src/process/capture/ProcessScenarioRuntimeValidation.ts)
- [src/process/capture/ProcessTerminalObservation.test.ts](src/process/capture/ProcessTerminalObservation.test.ts)
- [src/process/capture/ProcessTerminalObservation.ts](src/process/capture/ProcessTerminalObservation.ts)
- [src/process/capture/TerminalRenderer.test.ts](src/process/capture/TerminalRenderer.test.ts)
- [src/process/capture/TerminalRenderer.ts](src/process/capture/TerminalRenderer.ts)
- [src/windows/WindowsNativeLoader.test.ts](src/windows/WindowsNativeLoader.test.ts)
- [src/windows/WindowsNativeLoader.ts](src/windows/WindowsNativeLoader.ts)
- [src/windows/WindowsOwnedProcess.test.ts](src/windows/WindowsOwnedProcess.test.ts)
- [src/windows/WindowsOwnedProcess.ts](src/windows/WindowsOwnedProcess.ts)
- [src/windows/WindowsPrivateRuntime.test.ts](src/windows/WindowsPrivateRuntime.test.ts)
- [src/windows/WindowsPrivateRuntime.ts](src/windows/WindowsPrivateRuntime.ts)
- [tests/boundary/process/darwinProcessRunTokenReader.test.ts](tests/boundary/process/darwinProcessRunTokenReader.test.ts)
- [tests/boundary/process/processCaptureLifecycle.test.ts](tests/boundary/process/processCaptureLifecycle.test.ts)
- [tests/boundary/process/processCaptureNormalization.test.ts](tests/boundary/process/processCaptureNormalization.test.ts)
- [tests/boundary/process/processCaptureProgress.test.ts](tests/boundary/process/processCaptureProgress.test.ts)
- [tests/boundary/process/processCaptureTerminal.test.ts](tests/boundary/process/processCaptureTerminal.test.ts)
- [tests/boundary/process/processFilesystemCoverageAdapters.test.ts](tests/boundary/process/processFilesystemCoverageAdapters.test.ts)
- [tests/boundary/process/processPreparation.test.ts](tests/boundary/process/processPreparation.test.ts)
- [tests/boundary/process/processSnapshotHandleOwnership.test.ts](tests/boundary/process/processSnapshotHandleOwnership.test.ts)
- [tests/boundary/process/processTruncationAdapters.test.ts](tests/boundary/process/processTruncationAdapters.test.ts)
- [tests/boundary/process/providerProcess.test.ts](tests/boundary/process/providerProcess.test.ts)
- [tests/fixtures/processRunTokenParserProbe.swift](tests/fixtures/processRunTokenParserProbe.swift)
- [tests/fixtures/processRunTokenSnapshotProbe.swift](tests/fixtures/processRunTokenSnapshotProbe.swift)
- [tests/fixtures/windows-native-inspection-failure.cc](tests/fixtures/windows-native-inspection-failure.cc)
- [tests/fixtures/windows/processBoundary.cc](tests/fixtures/windows/processBoundary.cc)
- [tests/process-global/filesystemSnapshotFallbackCancellation.test.ts](tests/process-global/filesystemSnapshotFallbackCancellation.test.ts)

</details>



This page details REA's process capture subsystem (`src/process/capture/`) [src/process/capture/ProcessHarness.ts:1-77](), focusing on how it manages process ownership, command identity (`src/process/ProcessOwnership.ts`) [src/process/ProcessOwnership.ts:1-173](), filesystem snapshots (`src/process/capture/FilesystemSnapshot.ts`) [src/process/capture/FilesystemSnapshot.ts:1-154](), and the lifecycle of captured processes including cancellation, timeout handling, and cleanup. It also covers Windows-owned processes and the native addon (`native/windows/`) [native/windows/src/filesystem.cc:1-124]() used for low-level filesystem and process isolation.

## Process Capture Subsystem Overview

The process capture subsystem runs a caller-selected command and records bounded evidence about its terminal behavior, scheduled interactions, process lifetime, and selected filesystem state. It is designed to compare two direct runs of the same scenario, such as an authority build and a reconstruction. The command runs with the current user's permissions and inherits the host environment before applying explicit scenario overrides. 

Capturing new scenarios requires Linux or macOS with a working native PTY backend (`@lydell/node-pty`) [src/process/capture/ProcessCaptureLifecycle.ts:8-12](). Scenarios are validated via `processScenarioSchema` [src/domain/process/processScenario.ts:1-68]() and executed through `captureProcessScenario()` [src/process/capture/ProcessHarness.ts:1-70]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Scenario Definition and CLI"]
        S["process.json Scenario File"] --> C["rea capture-process ./scenario.json"]
    end

    subgraph CodeEntitySpace["src/process/capture/"]
        C --> PH["ProcessHarness.ts: captureProcessScenario()"]
        PH --> PCL["ProcessCaptureLifecycle.ts"]
        PCL --> PT["ProcessTimer.ts & ProcessCaptureClock.ts"]
        PCL --> FS["FilesystemSnapshot.ts"]
    end

    subgraph SystemExecution["Runtime and OS Seam"]
        PCL --> PTY["@lydell/node-pty PTY Terminal"]
        PCL --> PO["ProcessOwnership.ts Host Inspection"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px;
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px;
    style SystemExecution fill:none,stroke:#333,stroke-width:2px;
```

Sources:
- [src/domain/process/processScenario.ts:1-68]()
- [src/process/capture/ProcessHarness.ts:1-70]()
- [src/process/capture/ProcessCaptureLifecycle.ts:1-12]()
- [src/process/capture/FilesystemSnapshot.ts:1-154]()

## Process Ownership and Command Identity

REA establishes strict ownership over launched processes to ensure bounded cleanup and prevent interference with unrelated tasks [src/process/ProcessOwnership.ts:1-173](). Ownership is anchored by a `runId` and injected into process environments via `REA_PROCESS_RUN_ID` [src/domain/process/processScenario.ts:19-21]() or verified through token-based inspection.

The `OwnedProcessGroup` interface defines the proof required before REA may signal or clean up a process group [src/process/ProcessOwnership.ts:39-71](). Operating-system process table snapshots are normalized into `ProcessTableEntry` records (`pid`, `parentPid`, `processGroupId`, `state`, `command`) [src/process/ProcessOwnership.ts:84-93]().

```mermaid
graph TD
    subgraph NaturalLanguageSpace["Process Ownership & Lineage"]
        OG["OwnedProcessGroup (runId, leaderPid)"] --> L["ProcessTableEntry[] Snapshot"]
    end

    subgraph CodeEntitySpace["src/process/ProcessOwnership.ts"]
        L --> POH["ProcessOwnershipHost interface"]
        POH --> SP_HOST["systemProcessOwnershipHost"]
        SP_HOST --> L_PROC["liveProcesses() & descendantsOf()"]
        L_PROC --> OPL["observeOwnedProcessGroups()"]
    end

    subgraph Verification["Run Tokens & Validation"]
        OPL --> RPT["readProcessRunTokens()"]
        RPT --> RES["ProcessLineageObservation ('verified' | 'unavailable')"]
    end

    style NaturalLanguageSpace fill:none,stroke:#333,stroke-width:2px;
    style CodeEntitySpace fill:none,stroke:#333,stroke-width:2px;
    style Verification fill:none,stroke:#333,stroke-width:2px;
```

The `ProcessOwnershipHost` interface abstracts operating-system seams (`listProcesses`, `environment`, `runTokens`, `processIdentities`, `captureBaseline`, `signalGroup`) [src/process/ProcessOwnership.ts:1-173](). `observeOwnedProcessGroups()` inspects group health and verifies descendant token alignment before taking action [src/process/ProcessOwnershipObservation.ts:71-134]().

Sources:
- [src/domain/process/processScenario.ts:19-21]()
- [src/process/ProcessOwnership.ts:39-93]()
- [src/process/ProcessOwnershipObservation.ts:71-134]()

## Filesystem Snapshots

Filesystem state capture relies on `snapshotRoots()` to record file metadata and contents across specified paths before and after process execution [src/process/capture/FilesystemSnapshot.ts:154-186](). Changes are classified by `classifyFilesystemEffects()` into created, deleted, modified, or unchanged entries [src/process/capture/ProcessFilesystemEffects.ts:1-50]().

Independent hash budgets allow full-file SHA-256 computation even when terminal text streams are truncated. Path lookups are managed via `lookupPath()` to distinguish absence (`ENOENT`, `ENOTDIR`) from access restrictions [src/process/capture/FilesystemSnapshot.ts:129-152]().

Sources:
- [src/process/capture/FilesystemSnapshot.ts:129-186]()
- [src/process/capture/ProcessFilesystemEffects.ts:1-50]()

## Cancellation, Timeouts and Lifecycle

The `captureProcessScenario()` runner manages the execution lifecycle, coordinating timeout monitors (`ProcessTimer`), process samplers, terminal recording, and cleanup phases [src/process/capture/ProcessHarness.ts:1-124]().

Cancellation signals via `AbortSignal` are monitored across filesystem snapshot operations and PTY event loops using `assertNotCancelled()` [src/process/capture/FilesystemSnapshot.ts:1-79](). If a timeout occurs, `retainRootSignaller` binds to the root start identity before sending termination signals (`SIGTERM`/`SIGKILL`) [src/process/capture/ProcessHarness.ts:113-176](). Resources are managed under `ProcessCaptureResourceScope` [src/process/capture/ProcessHarness.ts:58-64]().

Sources:
- [src/process/capture/FilesystemSnapshot.ts:1-79]()
- [src/process/capture/ProcessHarness.ts:58-176]()

## Windows Owned Processes and Native Addon

On Windows x64 hosts, REA utilizes a Node-API 8 native addon (`native/windows/`) verified via `verifyWindowsNativeAuthority()` [scripts/verify-windows-native.mjs:33-36]() to enforce security boundaries:

- **Filesystem Admittance**: `openFile()` validates absolute local NTFS drive paths, opening components with `FILE_FLAG_OPEN_REPARSE_POINT` and `FILE_FLAG_BACKUP_SEMANTICS` while rejecting reparse points and alternate streams [native/windows/src/filesystem.cc:64-104]().
- **File Identity**: Stable 128-bit file identities and final path resolutions are queried via `identity()` using `GetFileInformationByHandleEx` and `GetFinalPathNameByHandleW` [native/windows/src/filesystem.cc:106-124]().

Sources:
- [scripts/verify-windows-native.mjs:33-36]()
- [native/windows/src/filesystem.cc:64-124]()

---

# Page: Testing and Verification

# Testing and Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/generate-mcp-tool-catalog.mjs](scripts/generate-mcp-tool-catalog.mjs)
- [scripts/lib/test-projects.d.mts](scripts/lib/test-projects.d.mts)
- [scripts/lib/test-projects.mjs](scripts/lib/test-projects.mjs)
- [scripts/lint/index.mjs](scripts/lint/index.mjs)
- [scripts/lint/rules/no-shared-module-mock.d.mts](scripts/lint/rules/no-shared-module-mock.d.mts)
- [scripts/lint/rules/no-shared-module-mock.mjs](scripts/lint/rules/no-shared-module-mock.mjs)
- [tests/boundary/filesystem/ciTestProjects.test.ts](tests/boundary/filesystem/ciTestProjects.test.ts)
- [tests/process-global/directAnalysisStatFailure.test.ts](tests/process-global/directAnalysisStatFailure.test.ts)
- [tsconfig.build.json](tsconfig.build.json)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



REA employs a comprehensive testing and verification strategy to ensure correctness and robustness across its layered architecture [vitest.config.ts:38-96](). This strategy encompasses a variety of test tiers configured via Vitest [vitest.config.ts:35-180](), simulated environments with fakes and fixtures, real-provider verification workflows, and analysis efficiency evaluations. The approach balances fast local feedback with trustworthy end-to-end validation involving production tools like Hopper and Ghidra.

---

## Test Strategy Overview

The testing approach spans core tiers configured in `vitest.config.ts` [vitest.config.ts:38-96]() and managed via test project definitions [scripts/lib/test-projects.mjs:4-87]():

- **Domain and Unit Tests:** Verify pure, provider-neutral domain and contract modules without launching subprocesses [vitest.config.ts:40-45]().
- **Composition Tests:** Assemble provider-neutral sessions and registries, exercising application-layer wiring [vitest.config.ts:53-58]().
- **Boundary Tests:** Verify real production boundaries (filesystem, process, network, browser, CLI, or provider), including in-memory MCP session boundaries [vitest.config.ts:59-83]().
- **Acceptance Tests:** Exercise compiled CLI or MCP journeys end-to-end [vitest.config.ts:84-84]().
- **Conformance Tests:** Use source-built, capability-parameterized corpora across languages and target formats [vitest.config.ts:86-90]().
- **Evaluation Tests:** Verify deterministic evaluator parsing, scoring, and report generation [vitest.config.ts:91-96]().

---

### Testing Tiers and Code Entities

```mermaid
graph TD
    NL1["Natural Language Space: Test Tiers"]
    CE1["Code Entity Space: Test Suites and Vitest Projects"]
    
    NL1 -->|Domain & Unit Tests| CE1_domain["src/domain/**/*.test.ts"]
    NL1 -->|Composition Tests| CE1_composition["tests/composition/**/*.test.ts"]
    NL1 -->|Boundary Tests| CE1_boundary["tests/boundary/**/*.test.ts"]
    NL1 -->|Acceptance Tests| CE1_acceptance["tests/acceptance/**/*.test.ts"]
    NL1 -->|Conformance Tests| CE1_conformance["tests/conformance/**/*.test.ts"]
    NL1 -->|Evaluation Tests| CE1_evaluation["tests/evaluation/**/*.test.ts"]
    
    CE1_domain -->|Configured in| vitest_cfg["vitest.config.ts"]
    CE1_composition -->|Configured in| vitest_cfg
    CE1_boundary -->|Configured in| vitest_cfg
    CE1_acceptance -->|Configured in| vitest_cfg
    CE1_conformance -->|Configured in| vitest_cfg
    CE1_evaluation -->|Configured in| vitest_cfg
```
Sources: `vitest.config.ts:38-96`, `scripts/lib/test-projects.mjs:4-87`

---

## Vitest Testing Configuration and Execution

Vitest drives automated test execution, dividing suites into dedicated projects with customized isolation and worker policies [vitest.config.ts:38-132](). Canonical test file ownership is enforced to guarantee every `.test.ts` file belongs to exactly one test project [tests/boundary/filesystem/ciTestProjects.test.ts:68-100](), [scripts/lib/test-projects.mjs:91-114]().

| Tier | Location Pattern | Isolation Type | Max Workers | Notes |
|---|---|---|---|---|
| domain | `src/{contracts,domain}/**/*.test.ts` | threads | ≤2 | Pure, provider-neutral code, no process-global state [vitest.config.ts:40-45]() |
| services | `src/application/**/*.test.ts` | threads | ≤2 | Uses recording ports; no process-global state [vitest.config.ts:46-51]() |
| adapters | `src/*.test.ts`, `src/{artifacts,browser,...}/**/*.test.ts` | forks | ≤2 | Covers provider adapters and boundary layers [vitest.config.ts:52-52]() |
| composition | `tests/composition/**/*.test.ts` | threads | ≤2 | Provider-neutral session and registry wiring [vitest.config.ts:53-58]() |
| boundary | `tests/boundary/**/*.test.ts` | forks | ≤2 | Focuses on a single production boundary [vitest.config.ts:59-59]() |
| cli-boundary | `tests/boundary/cli/**/*.test.ts` | forks | ≤2 | CLI command and process checks with memory limits [vitest.config.ts:60-69]() |
| process-boundary | `tests/boundary/process/**/*.test.ts` | forks | ≤2 | Serialized lane due to shared host sampling resources [vitest.config.ts:70-77]() |
| mcp-boundary | `tests/boundary/mcp/**/*.test.ts` | threads | ≤2 | Each file manages in-memory MCP session lifecycle [vitest.config.ts:78-83]() |
| acceptance | `tests/acceptance/**/*.test.ts` | forks | ≤2 | Exercises compiled CLI or MCP journeys [vitest.config.ts:84-84]() |
| process-global | `tests/process-global/**/*.test.ts` | forks | ≤2 | For tests with process-global state dependencies [vitest.config.ts:85-85]() |
| conformance | `tests/conformance/**/*.test.ts` | threads | ≤2 | Uses source-built conformance input corpora [vitest.config.ts:86-90]() |
| evaluation | `tests/evaluation/**/*.test.ts` | threads | ≤2 | Deterministic evaluator and scoring tests [vitest.config.ts:91-96]() |

---

### Test Orchestration and Verification Flow

```mermaid
graph TD
    subgraph NaturalLanguage ["Natural Language Verification Lanes"]
      NL_Local["Local Developer Feedback"]
      NL_CI["Continuous Integration Gate"]
      NL_Release["Package & Release Verification"]
    end

    subgraph CodeSpace ["Code Entities & Scripts"]
      CS_Vitest["vitest run vitest.config.ts"]
      CS_Verify["Real-Provider Scripts scripts/verify-real-*"]
      CS_Package["Package Verification scripts/verify-package*"]
    end

    NL_Local -->|Run unit/fast/boundary| CS_Vitest
    NL_CI -->|Execute parallel shards| CS_Vitest
    NL_CI -->|Run provider checks| CS_Verify
    NL_Release -->|Exercise published artifacts| CS_Package
```
Sources: `vitest.config.ts:134-180`, `tests/boundary/filesystem/ciTestProjects.test.ts:68-115`

---

## Fake and Fixture Usage

To support fast and deterministic test runs, REA uses fakes and fixtures extensively:
- **Fake Provider Seams:** Simulating provider backends (`fakeHopper`, `fakeGhidra`, `fakeCdpBrowser`) for boundary and composition tests without launching real external processes.
- **Fixtures:** Maintained static corpora (decompiled binaries, JavaScript/Electron app snapshots, managed assembly fixtures).
- **MCP Harnesses:** In-memory client-server exchange simulation at the protocol layer.

For details, see [Unit, Boundary and Composition Tests](#8.1).
Sources: `vitest.config.ts:38-96`

---

## Conformance Fixtures and Trust Gates

REA validates parser and analyzer correctness against source-built conformance corpora across languages (C, ObjC, Swift, napi, ghidra, ida, native). These exercise build/verify fixture scripts, conformance replay, and trust gate logic.

For details, see [Conformance Fixtures and Trust Gates](#8.2).
Sources: `vitest.config.ts:86-90`, `scripts/lib/test-projects.mjs:32-37`

---

## Real-Provider and Package Verification

Beyond simulated environments, REA verifies critical paths using real toolchains and package installation checks:
- **Real-Provider Verifiers:** Scripts like `scripts/verify-real-hopper`, `verify-real-ghidra`, `verify-real-browser`, `verify-native-ui`, and `verify-windows-native`.
- **Package Verification Family:** `verify-package*` scripts validating installation, environment, artifacts, managed components, prompts, and published packages.

For details, see [Real-Provider and Package Verification](#8.3).
Sources: `tests/boundary/filesystem/ciTestProjects.test.ts:102-114`

---

## Analysis Efficiency Experiments and Evaluations

REA measures and evaluates agent analysis effectiveness using the `experiments/analysis-efficiency` corpus, measure/compare harnesses, agent trial scripts, and `tests/evaluation` model evaluations.

For details, see [Analysis Efficiency Experiments and Evaluations](#8.4).
Sources: `vitest.config.ts:91-96`

---

## Further Reading

For detailed guides on each test tier and verification suite, see:

- [Unit, Boundary and Composition Tests](#8.1) — Vitest setup, boundary tests against fake seams (`fakeHopper`, `fakeGhidra`, `fakeCdpBrowser`, jadx fixtures), MCP harnesses, contract snapshot and schema validity tests.
- [Conformance Fixtures and Trust Gates](#8.2) — Source-built conformance corpora (C, ObjC, Swift, napi, ghidra, ida, native), build/verify fixture scripts, conformance replay and trust gate logic, managed conformance manifest.
- [Real-Provider and Package Verification](#8.3) — `scripts/verify-real-hopper`, `verify-real-ghidra`, `verify-real-browser`, `verify-native-ui`, `verify-windows-native`, and the `verify-package*` family.
- [Analysis Efficiency Experiments and Evaluations](#8.4) — The `experiments/analysis-efficiency` corpus, measure/compare harnesses, agent trial scripts, and `tests/evaluation` model evals.

Sources: `vitest.config.ts:1-180`, `scripts/lib/test-projects.mjs:1-114`, `tests/boundary/filesystem/ciTestProjects.test.ts:1-115`

---

# Page: Unit, Boundary and Composition Tests

# Unit, Boundary and Composition Tests

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [scripts/generate-mcp-tool-catalog.mjs](scripts/generate-mcp-tool-catalog.mjs)
- [scripts/lib/test-projects.d.mts](scripts/lib/test-projects.d.mts)
- [scripts/lib/test-projects.mjs](scripts/lib/test-projects.mjs)
- [scripts/lint/index.mjs](scripts/lint/index.mjs)
- [scripts/lint/rules/no-shared-module-mock.d.mts](scripts/lint/rules/no-shared-module-mock.d.mts)
- [scripts/lint/rules/no-shared-module-mock.mjs](scripts/lint/rules/no-shared-module-mock.mjs)
- [src/contracts/compactInputSchema.test.ts](src/contracts/compactInputSchema.test.ts)
- [src/contracts/compactInputSchema.ts](src/contracts/compactInputSchema.ts)
- [src/contracts/inputSchemaPresentation.ts](src/contracts/inputSchemaPresentation.ts)
- [src/contracts/jsonSchemaKeywords.ts](src/contracts/jsonSchemaKeywords.ts)
- [src/contracts/toolInputReferences.test.ts](src/contracts/toolInputReferences.test.ts)
- [src/contracts/toolOutputReferences.test.ts](src/contracts/toolOutputReferences.test.ts)
- [src/contracts/toolSchemaMetadata.ts](src/contracts/toolSchemaMetadata.ts)
- [src/domain/desktop/appTaskReaders.ts](src/domain/desktop/appTaskReaders.ts)
- [src/domain/portableBundleName.ts](src/domain/portableBundleName.ts)
- [tests/boundary/filesystem/ciTestProjects.test.ts](tests/boundary/filesystem/ciTestProjects.test.ts)
- [tests/boundary/mcp/browserComparisonInput.test.ts](tests/boundary/mcp/browserComparisonInput.test.ts)
- [tests/boundary/mcp/compactInputSchemaMcp.test.ts](tests/boundary/mcp/compactInputSchemaMcp.test.ts)
- [tests/boundary/mcp/outputSchemaSemanticConstraints.test.ts](tests/boundary/mcp/outputSchemaSemanticConstraints.test.ts)
- [tests/boundary/mcp/outputValidatorReuse.test.ts](tests/boundary/mcp/outputValidatorReuse.test.ts)
- [tests/boundary/mcp/toolSchemaValidity.test.ts](tests/boundary/mcp/toolSchemaValidity.test.ts)
- [tests/boundary/providers/desktopTaskPython.test.ts](tests/boundary/providers/desktopTaskPython.test.ts)
- [tests/boundary/providers/desktopTaskReaderAdmission.test.ts](tests/boundary/providers/desktopTaskReaderAdmission.test.ts)
- [tests/fixtures/mcpClientSchemaConstraints.ts](tests/fixtures/mcpClientSchemaConstraints.ts)
- [tests/process-global/directAnalysisStatFailure.test.ts](tests/process-global/directAnalysisStatFailure.test.ts)
- [tsconfig.build.json](tsconfig.build.json)
- [tsconfig.json](tsconfig.json)
- [vitest.config.ts](vitest.config.ts)

</details>



This page details the test strategy, Vitest configuration, boundary test seams, MCP harnesses, and contract validation frameworks used across the REA codebase. These tests ensure the correctness of individual modules, enforce module boundaries, and validate wire protocol compliance against fake and real provider environments.

Sources: `[vitest.config.ts:1-180]()`, `[tests/boundary/mcp/toolSchemaValidity.test.ts:1-65]()`

---

## Vitest Configuration and Test Tiers

The test suite runs on **Vitest** and is organized into a set of specialized test projects defined in `vitest.config.ts` [vitest.config.ts:1-180](). Each project enforces specific concurrency limits, execution pools (`threads` vs. `forks`), and isolation policies:

- `domain`: Pure domain and contract validation modules, running on thread pools with file isolation disabled (`isolate: false`) to minimize overhead `[vitest.config.ts:37-45]()`.
- `services`: Application layer services using recording ports and shared module graphs `[vitest.config.ts:46-51]()`.
- `adapters`: Provider adapter tests running in process forks (`pool: "forks"`) `[vitest.config.ts:52]()`.
- `composition`: Component orchestration and provider-neutral session assembly tests `[vitest.config.ts:53-58]()`.
- `boundary`: External seam and mock provider boundary tests `[vitest.config.ts:59]()`.
- `cli-boundary`: CLI command tests configured with a specialized memory ceiling (`execArgv: ["--max-old-space-size=512"]`) `[vitest.config.ts:60-69]()`.
- `process-boundary`: Serialized process-tree observation tests with file parallelism disabled (`fileParallelism: false`) `[vitest.config.ts:70-77]()`.
- `mcp-boundary`: MCP session and transport boundary tests using in-memory communication `[vitest.config.ts:78-83]()`.
- `acceptance`: End-to-end user journey verifications `[vitest.config.ts:84]()`.
- `process-global`: Global state regression checks `[vitest.config.ts:85]()`.
- `conformance`: Tests running against known-good binaries and corpora `[vitest.config.ts:86-90]()`.
- `evaluation`: Evaluator and analysis efficiency harness checks `[vitest.config.ts:91-95]()`.

Test project ownership is strictly checked via `ciTestProjects.test.ts` and `scripts/lib/test-projects.mjs`, ensuring that every tracked test file is assigned to exactly one source or built project `[tests/boundary/filesystem/ciTestProjects.test.ts:67-100]()`, `[scripts/lib/test-projects.mjs:91-114]()`.

### Vitest Project Execution Policy Architecture

```mermaid
graph TD
    cfg["vitest.config.ts"] --> projects["TEST_PROJECTS (SOURCE_TEST_PROJECTS + BUILT_TEST_PROJECTS)"]
    projects --> domainProj["domain"]
    projects --> cliProj["cli-boundary"]
    projects --> mcpProj["mcp-boundary"]
    projects --> boundProj["boundary"]
    
    domainProj --> domainPol["PROJECT_POLICIES.domain (threads, isolate: false)"]
    cliProj --> cliPol["PROJECT_POLICIES.cli-boundary (forks, max-old-space-size=512)"]
    mcpProj --> mcpPol["PROJECT_POLICIES.mcp-boundary (threads)"]
    boundProj --> boundPol["PROJECT_POLICIES.boundary (forks)"]
```
Sources: `[vitest.config.ts:1-180]`, `[scripts/lib/test-projects.mjs:1-115]`, `[tests/boundary/filesystem/ciTestProjects.test.ts:1-115]`

---

## Boundary Tests Against Fake Seams

Boundary tests verify interactions with external binary analysis suites, browsers, and runtimes without requiring full external installations.

### Fake CDP Browser (`fakeCdpBrowser`)
The CDP test harness spins up a local HTTP and WebSocket server simulating Chrome DevTools Protocol endpoints. This enables testing `CdpConnection` and `CdpPageCapture` workflows [tests/boundary/mcp/browserComparisonInput.test.ts:26-56]():
- **HTTP Seam**: Serves endpoint descriptors like `/json/version` and `/json/list` [tests/fixtures/fakeCdpBrowser.ts:44-71]().
- **WebSocket Seam**: Intercepts command messages, records interactions, and emits protocol events or test responses [tests/fixtures/fakeCdpBrowser.ts:88-151]().

### Hopper, Ghidra, and JADX Seams
- **`fakeHopper` and `fakeGhidra`**: Simulate Unix-socket NDJSON communication and headless Java bridge interactions, validating queue management, protocol error mapping, and reconnection logic [tests/boundary/mcp/ghidraMcpHarness.ts:43-73]().
- **JADX Fixtures**: APK analysis tests utilize stubbed APK structure outputs to exercise `JadxProvider` features without needing an external JADX binary.

### CDP Browser Test Interaction Flow

```mermaid
sequenceDiagram
    participant Test as "browserComparisonInput.test.ts"
    participant Fake as "fakeCdpBrowser (startFakeCdpBrowser)"
    participant Prov as "CdpBrowserProvider"
    
    Test->>Fake: startFakeCdpBrowser({sensitiveShapes: true})
    Fake-->>Test: endpoint & allowedOrigin
    Test->>Prov: inspectPage(inspectWebPageInputSchema)
    Prov->>Fake: HTTP /json/list & WS Command
    Fake-->>Prov: Protocol Frames & WebSocket Events
    Prov-->>Test: Result<WebPageInspection>
```
Sources: `[tests/fixtures/fakeCdpBrowser.ts:16-162]`, `[tests/boundary/mcp/browserComparisonInput.test.ts:26-94]`, `[src/browser/CdpBrowserProvider.ts:1-50]`

---

## MCP Harnesses and Wire Compliance

MCP integration tests use an in-memory transport to exercise the REA server implementation (`EvidenceMcpServer`) alongside client message flows.

The MCP and session harnesses instantiate:
- An isolated temporary directory for target artifacts `[tests/boundary/mcp/ghidraMcpHarness.ts:74-92]()`.
- A `BinarySession` backed by an analysis provider registry `[tests/boundary/mcp/ghidraMcpHarness.ts:74-78]()`.
- An `@modelcontextprotocol/server` instance and an `@modelcontextprotocol/client` connected via `InMemoryTransport` `[tests/boundary/mcp/toolSchemaValidity.test.ts:1-11]()`.

These harnesses validate tool discovery, `open_binary` lifecycle actions, evidence management, and compact input schema profiles `[tests/boundary/mcp/compactInputSchemaMcp.test.ts:1-33]()`.

### MCP Harness Entity Association

```mermaid
graph TD
    client["Client (@modelcontextprotocol/client)"] -->|InMemoryTransport| transport["InMemoryTransport"]
    transport --> server["EvidenceMcpServer (src/server/EvidenceMcpServer.ts)"]
    server --> reg["registerTool / registerPrompt"]
    reg --> session["composeBinarySession (BinarySessionComposition.ts)"]
    session --> registry["AnalysisProviderRegistry"]
    registry --> provider["GhidraProvider (src/ghidra/GhidraProvider.ts)"]
```
Sources: `[tests/boundary/mcp/ghidraMcpHarness.ts:1-115]`, `[tests/boundary/mcp/compactInputSchemaMcp.test.ts:1-33]`, `[src/ghidra/GhidraProvider.ts:1-50]`

---

## Contract Snapshot, Schema Validity and Client Constraints

REA enforces strict JSON Schema compliance across its tool catalog using `ajv` (`Ajv2020`) and Zod schema bindings `[tests/boundary/mcp/toolSchemaValidity.test.ts:1-74]()`.

### Key Validation Functions and Metaschemas
- **`toolInputSchemaWithMetadata` & `toolOutputSchemaWithMetadata`**: Wrap canonical Zod schemas to inject descriptive metadata, parameter examples, and wire representations `[src/contracts/toolSchemaMetadata.ts:67-135]()`.
- **Strict Input Parity (`expectStrictInputSchemaParity`)**: Asserts that malformed inputs containing unexpected root keys fail both Zod parsing and AJV schema validation across tools like `open_binary`, `close_binary`, `read_bytes`, and `find_changed_behavior` `[tests/boundary/mcp/toolSchemaValidity.test.ts:35-64]()`.
- **Authority Hints (`expectKnownAuthorityHints`)**: Verifies that tool contracts declare correct authority properties (`readOnlyHint`, `destructiveHint`, `idempotentHint`, `openWorldHint`) `[tests/boundary/mcp/toolSchemaValidity.test.ts:67-153]()`.
- **Client Schema Constraints (`mcpClientSchemaConstraints.ts`)**: Enforces compatibility rules for strict gateways and specific AI client constraints (e.g. rejecting falsy array items, invalid boolean/empty-string literals in Gemini declarations, or Moonshot-incompatible reference shapes) `[tests/fixtures/mcpClientSchemaConstraints.ts:1-71]()`, `[tests/boundary/mcp/compactInputSchemaMcp.test.ts:137-173]()`.

Sources: `[tests/boundary/mcp/toolSchemaValidity.test.ts:1-173]`, `[src/contracts/toolSchemaMetadata.ts:65-135]`, `[tests/fixtures/mcpClientSchemaConstraints.ts:1-72]`, `[src/contracts/toolInputReferences.test.ts:1-107]`

---

# Page: Conformance Fixtures and Trust Gates

# Conformance Fixtures and Trust Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [bridge/ghidra/ReaGhidraBridge.java](bridge/ghidra/ReaGhidraBridge.java)
- [docs/guides/managed/managed-code-analysis.md](docs/guides/managed/managed-code-analysis.md)
- [docs/providers/ghidra-provider.md](docs/providers/ghidra-provider.md)
- [scripts/lib/real-ghidra-boundaries.mjs](scripts/lib/real-ghidra-boundaries.mjs)
- [scripts/lib/real-ghidra-namespace-annotations.mjs](scripts/lib/real-ghidra-namespace-annotations.mjs)
- [src/application/ReconstructionCoverageService.ts](src/application/ReconstructionCoverageService.ts)
- [src/application/ReconstructionObligationLedgerRequest.ts](src/application/ReconstructionObligationLedgerRequest.ts)
- [src/application/managed/ManagedApplicationGraphService.ts](src/application/managed/ManagedApplicationGraphService.ts)
- [src/application/managed/ManagedNativeVerificationService.platform.test.ts](src/application/managed/ManagedNativeVerificationService.platform.test.ts)
- [src/application/managed/ManagedNativeVerificationService.ts](src/application/managed/ManagedNativeVerificationService.ts)
- [src/application/managed/ManagedReconstructionService.test.ts](src/application/managed/ManagedReconstructionService.test.ts)
- [src/application/managed/ManagedReconstructionService.ts](src/application/managed/ManagedReconstructionService.ts)
- [src/contracts/officialToolContracts.ts](src/contracts/officialToolContracts.ts)
- [src/domain/managed/managedNativeVerification.ts](src/domain/managed/managedNativeVerification.ts)
- [src/domain/managed/managedNativeVerificationMatch.ts](src/domain/managed/managedNativeVerificationMatch.ts)
- [src/domain/managed/managedNativeVerificationSchemas.ts](src/domain/managed/managedNativeVerificationSchemas.ts)
- [src/domain/managed/managedNativeVerificationSource.test.ts](src/domain/managed/managedNativeVerificationSource.test.ts)
- [src/domain/managed/managedNativeVerificationSource.ts](src/domain/managed/managedNativeVerificationSource.ts)
- [src/domain/managed/managedReconstruction.ts](src/domain/managed/managedReconstruction.ts)
- [src/dotnet/ManagedMethodDefinitionRows.ts](src/dotnet/ManagedMethodDefinitionRows.ts)
- [src/ghidra/GhidraAnalysisProfile.ts](src/ghidra/GhidraAnalysisProfile.ts)
- [src/ghidra/GhidraClient.ts](src/ghidra/GhidraClient.ts)
- [src/ghidra/GhidraClientTypes.ts](src/ghidra/GhidraClientTypes.ts)
- [src/ghidra/GhidraDiagnostics.test.ts](src/ghidra/GhidraDiagnostics.test.ts)
- [src/ghidra/GhidraDiagnostics.ts](src/ghidra/GhidraDiagnostics.ts)
- [src/ghidra/GhidraFunctionValues.test.ts](src/ghidra/GhidraFunctionValues.test.ts)
- [src/ghidra/GhidraFunctionValues.ts](src/ghidra/GhidraFunctionValues.ts)
- [src/ghidra/GhidraInventoryValues.test.ts](src/ghidra/GhidraInventoryValues.test.ts)
- [src/ghidra/GhidraInventoryValues.ts](src/ghidra/GhidraInventoryValues.ts)
- [src/ghidra/GhidraProvider.behavior.test.ts](src/ghidra/GhidraProvider.behavior.test.ts)
- [src/ghidra/GhidraProvider.ts](src/ghidra/GhidraProvider.ts)
- [src/ghidra/GhidraProviderCapabilities.ts](src/ghidra/GhidraProviderCapabilities.ts)
- [src/ghidra/GhidraProviderClient.ts](src/ghidra/GhidraProviderClient.ts)
- [src/ghidra/GhidraRawProfileDigest.test.ts](src/ghidra/GhidraRawProfileDigest.test.ts)
- [src/ghidra/GhidraSnapshotCache.test.ts](src/ghidra/GhidraSnapshotCache.test.ts)
- [src/process/ProviderProcess.ts](src/process/ProviderProcess.ts)
- [src/process/ProviderProcessOutput.test.ts](src/process/ProviderProcessOutput.test.ts)
- [src/server/registerApplicationTools/traceSemantics.ts](src/server/registerApplicationTools/traceSemantics.ts)
- [src/server/registerInvestigationTools/helpers.ts](src/server/registerInvestigationTools/helpers.ts)
- [src/server/registerManagedWorkflowTools/compareManagedMembers.ts](src/server/registerManagedWorkflowTools/compareManagedMembers.ts)
- [src/server/registerManagedWorkflowTools/importManagedReconstruction.ts](src/server/registerManagedWorkflowTools/importManagedReconstruction.ts)
- [src/server/registerManagedWorkflowTools/projectManagedApplicationGraph.ts](src/server/registerManagedWorkflowTools/projectManagedApplicationGraph.ts)
- [src/server/registerManagedWorkflowTools/verifyManagedNativeBoundaries.ts](src/server/registerManagedWorkflowTools/verifyManagedNativeBoundaries.ts)
- [tests/boundary/cli/inlineEvidenceBundleKind.test.ts](tests/boundary/cli/inlineEvidenceBundleKind.test.ts)
- [tests/boundary/mcp/ghidraEvidenceMcp.test.ts](tests/boundary/mcp/ghidraEvidenceMcp.test.ts)
- [tests/boundary/mcp/ghidraInventoryMcp.test.ts](tests/boundary/mcp/ghidraInventoryMcp.test.ts)
- [tests/boundary/mcp/ghidraMcpHarness.ts](tests/boundary/mcp/ghidraMcpHarness.ts)
- [tests/boundary/mcp/ghidraProfileRefusalMcp.test.ts](tests/boundary/mcp/ghidraProfileRefusalMcp.test.ts)
- [tests/boundary/mcp/managedEvidenceReferencesMcp.test.ts](tests/boundary/mcp/managedEvidenceReferencesMcp.test.ts)
- [tests/boundary/mcp/managedNativeVerificationAdapters.test.ts](tests/boundary/mcp/managedNativeVerificationAdapters.test.ts)
- [tests/boundary/mcp/managedWorkflowUnknownIdentityMcp.test.ts](tests/boundary/mcp/managedWorkflowUnknownIdentityMcp.test.ts)
- [tests/boundary/mcp/workflowUnknownIdentityMcp.test.ts](tests/boundary/mcp/workflowUnknownIdentityMcp.test.ts)
- [tests/boundary/providers/ghidra/ghidraClient.fixture.ts](tests/boundary/providers/ghidra/ghidraClient.fixture.ts)
- [tests/boundary/providers/ghidra/ghidraClient.test.ts](tests/boundary/providers/ghidra/ghidraClient.test.ts)
- [tests/conformance/ghidra/namespaces.c](tests/conformance/ghidra/namespaces.c)
- [tests/conformance/providers/managed/managedNativeVerification.test.ts](tests/conformance/providers/managed/managedNativeVerification.test.ts)
- [tests/fixtures/fakeGhidra.mjs](tests/fixtures/fakeGhidra.mjs)

</details>



This page details REA's conformance fixture system, which provides source-built corpora for various languages (C, Objective-C, Swift, NAPI) and analysis targets (Ghidra, IDA, native binaries). It covers the build and verification scripts, the logic for conformance replay, and the trust gate mechanisms that ensure the reliability and consistency of analysis results.

Sources: [tests/conformance/README.md:1-6]()

## Source-Built Conformance Corpora

The REA conformance fixture system provides a set of source-built binaries that serve as semantic oracles for testing REA providers (such as the Hopper Bridge and Ghidra integration). These fixtures ensure that tool outputs for symbols, strings, and cross-references remain consistent across toolchain versions and platform updates.

Sources: [tests/conformance/README.md:1-6]()

## System Architecture

The fixture system consists of versioned source code, a generation script (`scripts/lib/conformance-fixtures.mjs`), a build wrapper (`scripts/build-conformance-fixtures.mjs`), and a verification script (`scripts/verify-conformance-fixtures.mjs`) that uses native tools (`nm`, `strings`, `file`) to validate resulting artifacts.

### Data Flow: Source to Verified Artifact

The following diagram bridges natural language concepts in the fixture system to their corresponding code entities in the codebase.

**Fixture Compilation and Validation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        S1["C_Source_Corpus"]
        S2["ObjC_Source_Corpus"]
        S3["Swift_Source_Corpus"]
        S4["Generated_Large_Fixture"]
    end

    subgraph "CodeEntitySpace"
        B1["build() in scripts/build-conformance-fixtures.mjs"]
        C1["xcrun clang compiler"]
        C2["xcrun swiftc compiler"]
        M1["manifest.json output"]
    end

    subgraph "VerificationSpace"
        V1["sha256() verification in scripts/verify-conformance-fixtures.mjs"]
        V2["nm -gU symbol extraction"]
        V3["strings section inspection"]
    end

    S1 & S2 & S3 & S4 --> B1
    B1 --> C1 & C2
    C1 & C2 --> M1
    M1 --> V1
    V1 --> V2 --> V3
```
Sources: [scripts/build-conformance-fixtures.mjs:42-177](), [scripts/verify-conformance-fixtures.mjs:17-49](), [tests/conformance/README.md:3-9]()

## Fixture Categories

REA maintains several categories of fixtures to exercise different aspects of the analysis engine:

| Fixture Name | Language | Purpose | Key Expectations |
| :--- | :--- | :--- | :--- |
| `c` | C | Basic call graph and global variable analysis | `_rea_entry`, `_rea_branch`, `_rea_leaf` [scripts/build-conformance-fixtures.mjs:48-49]() |
| `objc` | Objective-C | Class, protocol, and selector metadata | `_OBJC_CLASS_$_REAWidget`, `REAWidgetDelegate` [scripts/build-conformance-fixtures.mjs:117-118]() |
| `swift` | Swift | Mangled names, protocols, and structs | `REAService`, `REAProtocol`, `REARecord` [scripts/build-conformance-fixtures.mjs:161-167]() |
| `napi` | C | Node.js native addon symbol patterns | `_napi_register_module_v1`, `reaProbeOne` [scripts/build-conformance-fixtures.mjs:136-137]() |
| `large` | C (Generated) | Pagination boundary testing (1,205 functions) | `_rea_page_0000` to `_rea_page_1204` [scripts/lib/conformance-fixtures.mjs:3-15]() |
| `version-v1/v2` | C | Diffing and versioned analysis | Added symbol `_rea_added` in v2 [scripts/build-conformance-fixtures.mjs:80]() |

Sources: [scripts/build-conformance-fixtures.mjs:42-172](), [tests/conformance/README.md:11-16]()

## Build Implementation

The build process is managed by `scripts/build-conformance-fixtures.mjs`. It uses build tools to compile sources with flags that disable optimizations and inlining, ensuring the resulting binary structure matches the source intent.

### Key Functions

- **`build(name, sources, args, options)`**: The core compilation wrapper. It reads source contents, executes the compiler, calculates SHA-256 hashes for both source and artifact, and appends metadata to the manifest [scripts/build-conformance-fixtures.mjs:194-223]().
- **`sourceDigest(sources)`**: Generates a deterministic hash of all source files involved in a fixture by sorting them by path before hashing [scripts/lib/conformance-fixtures.mjs:24-30](). This ensures that input ordering does not affect the digest [tests/conformance/providers/conformanceFixtures.test.ts:16]().

Sources: [scripts/build-conformance-fixtures.mjs:194-223](), [scripts/lib/conformance-fixtures.mjs:24-30](), [tests/conformance/providers/conformanceFixtures.test.ts:16]()

## Pagination Boundary Testing (`large.c`)

The `large` fixture is generated programmatically to contain exactly 1,205 functions and strings [scripts/lib/conformance-fixtures.mjs:3-8](). This specific number is chosen to test pagination boundaries for providers that might default to 500 or 1,000 items per request [tests/conformance/README.md:12-14]().

- **Generation**: The `generateLargeFixture` function creates `rea_inventory_NNNN` functions, each containing a unique string and returning its index [scripts/lib/conformance-fixtures.mjs:18-23]().
- **Verification**: `scripts/verify-conformance-fixtures.mjs` uses `verifyCount` to ensure the compiled binary contains the expected occurrences of prefixes in its symbol table and string sections [scripts/verify-conformance-fixtures.mjs:59-68]().

Sources: [scripts/lib/conformance-fixtures.mjs:8-23](), [scripts/verify-conformance-fixtures.mjs:37-48](), [tests/conformance/providers/conformanceFixtures.test.ts:11-16]()

## Verification Logic and Versioning

The `scripts/verify-conformance-fixtures.mjs` script performs post-build validation to ensure the environment is correctly producing valid binaries [scripts/verify-conformance-fixtures.mjs:23-24]().

Only source files are versioned in the repository. The build output directory, including the manifest, is ignored by version control and must be generated locally [tests/conformance/README.md:8-9]().

The manifest includes:
- **`schemaVersion`**: The schema version identifier [scripts/build-conformance-fixtures.mjs:180]().
- **`platform` & `architecture`**: Captures the environment where fixtures were built [scripts/build-conformance-fixtures.mjs:181-182]().
- **`compiler` metadata**: Stores the path, version, and exact arguments used for every fixture [scripts/build-conformance-fixtures.mjs:220]().
- **`artifactSha256`**: Used to verify that the binary on disk matches the one recorded at build time [scripts/build-conformance-fixtures.mjs:214]().

Sources: [scripts/build-conformance-fixtures.mjs:179-192](), [scripts/verify-conformance-fixtures.mjs:12-24](), [tests/conformance/README.md:4-9]()

## Conformance Replay and Trust Gates

REA employs a conformance replay and trust gate system to validate the output of its analysis providers. This system ensures that results produced by various tools are consistent with expected behavior and do not diverge unexpectedly.

### Conformance Manifests

Conformance manifests define claims and scenarios that REA providers must satisfy. Each manifest specifies:
- **`manifest_id`**: A unique identifier for the manifest.
- **`verifier`**: The ID and version of the verifier responsible for evaluating the claims.
- **`environment`**: The platform, architecture, and runtime for which the claims are valid.
- **`skill_digests`**: SHA-256 hashes of the skills being verified.
- **`claims`**: An array of individual claims, each with a `claim_id`, `scenario`, `artifact_sha256s`, and the `provider` responsible.

Sources: [docs/verification/managed-conformance-manifest.json:1-201]()

### Trust Gate Logic

The `src/domain/conformanceTrustGate.ts` module defines the core logic for evaluating conformance claims by comparing actual analysis results against expected outcomes across several dimensions.

**Key Concepts:**
- **`dimensionResultSchema`**: Describes the result of comparing a single dimension (e.g., `exit_code`, `stdout`, `filesystem`) [src/domain/conformanceTrustGate.ts:9-14]().
- **`trustGateResultSchema`**: Represents the overall verdict for a scenario (`pass`, `unknown`, `fail`) [src/domain/conformanceTrustGate.ts:28-38]().
- **Volatile Dimensions**: Dimensions like `timing`, `timestamp`, `pid`, and `duration_ms` are excluded from strict comparison [src/domain/conformanceTrustGate.ts:44-52]().
- **Semantic Dimensions**: Critical content dimensions that are strictly evaluated (`exit_code`, `stdout`, `stderr`, `filesystem`, `process`) [src/domain/conformanceTrustGate.ts:55-65]().
- **`EvidenceView`**: A normalized representation of evidence extracting values, evidence IDs, and status [src/domain/conformanceTrustGate.ts:69-74]().

**Trust Gate Evaluation Flow**
```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
        A1["Actual_Execution_Evidence"]
        A2["Expected_Oracle_Evidence"]
    end

    subgraph "CodeEntitySpace"
        B1["evidenceView() in src/domain/conformanceTrustGate.ts"]
        B2["evaluateTrustGate() logic"]
        B3["compareDimension() implementation"]
    end

    subgraph "VerdictSpace"
        V1["DimensionResult Match or Mismatch"]
        V2["First_Divergence_Capture"]
        V3["TrustGateResult Verdict pass/fail/unknown"]
    end

    A1 --> B1
    A2 --> B1
    B1 --> B2
    B2 --> B3
    B3 --> V1
    V1 --> V2 --> V3
```
Sources: [src/domain/conformanceTrustGate.ts:9-74](), [src/domain/conformanceTrustGate.ts:144-166](), [src/domain/conformanceTrustGate.ts:214-399]()

### Conformance Replay

The conformance replay mechanism re-executes scenarios and compares outputs against stored oracles to prevent regressions.

**Conformance Replay Workflow**
```mermaid
graph TD
    A["Manifest_File"] --> B["ConformancePackage loadClaims"]
    B --> C["Select_Claim_Scenario"]
    C --> D["ConformanceReplay execution"]
    D --> E["Capture_Actual_Evidence"]
    E --> F["evaluateTrustGate() comparison"]
    F --> G["TrustGateResult Report"]
```
Sources: [docs/verification/managed-conformance-manifest.json:1-201](), [src/domain/conformancePackage.ts:1-100](), [src/domain/conformanceReplay.ts:10-100](), [src/domain/conformanceTrustGate.ts:214-399]()

---

# Page: Real-Provider and Package Verification

# Real-Provider and Package Verification

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [native/windows/README.md](native/windows/README.md)
- [native/windows/src/addon.cc](native/windows/src/addon.cc)
- [native/windows/src/authority.hpp](native/windows/src/authority.hpp)
- [native/windows/src/filesystem.cc](native/windows/src/filesystem.cc)
- [native/windows/src/process.cc](native/windows/src/process.cc)
- [scripts/build-windows-native.mjs](scripts/build-windows-native.mjs)
- [scripts/fixtures/page-cdp-proxy.mjs](scripts/fixtures/page-cdp-proxy.mjs)
- [scripts/lib/browser-module-e2e.mjs](scripts/lib/browser-module-e2e.mjs)
- [scripts/lib/browser-nested-source-map-e2e.mjs](scripts/lib/browser-nested-source-map-e2e.mjs)
- [scripts/lib/browser-network-e2e.mjs](scripts/lib/browser-network-e2e.mjs)
- [scripts/lib/browser-process-startup.mts](scripts/lib/browser-process-startup.mts)
- [scripts/lib/browser-runtime-e2e.mjs](scripts/lib/browser-runtime-e2e.mjs)
- [scripts/lib/browser-runtime-fixture-lifecycle.mjs](scripts/lib/browser-runtime-fixture-lifecycle.mjs)
- [scripts/lib/browser-script-export-e2e.mjs](scripts/lib/browser-script-export-e2e.mjs)
- [scripts/lib/browser-source-map-e2e.mjs](scripts/lib/browser-source-map-e2e.mjs)
- [scripts/lib/real-ghidra-socket-boundary.mjs](scripts/lib/real-ghidra-socket-boundary.mjs)
- [scripts/lib/real-hopper-boundaries.mjs](scripts/lib/real-hopper-boundaries.mjs)
- [scripts/lib/real-hopper-cli-selectors.mjs](scripts/lib/real-hopper-cli-selectors.mjs)
- [scripts/lib/real-hopper-search.d.mts](scripts/lib/real-hopper-search.d.mts)
- [scripts/lib/real-hopper-search.mjs](scripts/lib/real-hopper-search.mjs)
- [scripts/lib/real-hopper-semantic.d.mts](scripts/lib/real-hopper-semantic.d.mts)
- [scripts/lib/real-hopper-semantic.mjs](scripts/lib/real-hopper-semantic.mjs)
- [scripts/lib/verifier-cleanup.d.mts](scripts/lib/verifier-cleanup.d.mts)
- [scripts/lib/verifier-cleanup.mjs](scripts/lib/verifier-cleanup.mjs)
- [scripts/lib/windows-capabilities.mts](scripts/lib/windows-capabilities.mts)
- [scripts/verify-browser-dom-destinations.mjs](scripts/verify-browser-dom-destinations.mjs)
- [scripts/verify-frida.mjs](scripts/verify-frida.mjs)
- [scripts/verify-linux-setup-e2e.mjs](scripts/verify-linux-setup-e2e.mjs)
- [scripts/verify-package.mjs](scripts/verify-package.mjs)
- [scripts/verify-real-browser.mjs](scripts/verify-real-browser.mjs)
- [scripts/verify-real-hopper.mjs](scripts/verify-real-hopper.mjs)
- [scripts/verify-windows-native-artifact.mjs](scripts/verify-windows-native-artifact.mjs)
- [scripts/verify-windows-native-inspection.mjs](scripts/verify-windows-native-inspection.mjs)
- [scripts/verify-windows-native.mjs](scripts/verify-windows-native.mjs)
- [scripts/windows-capabilities.mjs](scripts/windows-capabilities.mjs)
- [src/ghidra/GhidraTransport.ts](src/ghidra/GhidraTransport.ts)
- [src/hopper/HopperProviderCapabilities.ts](src/hopper/HopperProviderCapabilities.ts)
- [src/identity.ts](src/identity.ts)
- [src/javascript/analysis/JavaScriptAnalysisSourceTransfer.test.ts](src/javascript/analysis/JavaScriptAnalysisSourceTransfer.test.ts)
- [src/javascript/analysis/JavaScriptAnalysisSourceTransfer.ts](src/javascript/analysis/JavaScriptAnalysisSourceTransfer.ts)
- [src/process/WindowsAuthority.ts](src/process/WindowsAuthority.ts)
- [src/windows/WindowsNativeLoader.test.ts](src/windows/WindowsNativeLoader.test.ts)
- [src/windows/WindowsNativeLoader.ts](src/windows/WindowsNativeLoader.ts)
- [src/windows/WindowsOwnedProcess.test.ts](src/windows/WindowsOwnedProcess.test.ts)
- [src/windows/WindowsOwnedProcess.ts](src/windows/WindowsOwnedProcess.ts)
- [src/windows/WindowsPrivateRuntime.test.ts](src/windows/WindowsPrivateRuntime.test.ts)
- [src/windows/WindowsPrivateRuntime.ts](src/windows/WindowsPrivateRuntime.ts)
- [tests/boundary/browser/browserProcessStartup.test.ts](tests/boundary/browser/browserProcessStartup.test.ts)
- [tests/boundary/browser/cdpSvgXlinkHref.test.ts](tests/boundary/browser/cdpSvgXlinkHref.test.ts)
- [tests/boundary/browser/domVerifierCleanup.test.ts](tests/boundary/browser/domVerifierCleanup.test.ts)
- [tests/boundary/browser/runtimeFixtureCleanup.test.ts](tests/boundary/browser/runtimeFixtureCleanup.test.ts)
- [tests/boundary/cli/javascriptArtifactBomRanges.test.ts](tests/boundary/cli/javascriptArtifactBomRanges.test.ts)
- [tests/boundary/filesystem/javascriptArtifactBomRanges.test.ts](tests/boundary/filesystem/javascriptArtifactBomRanges.test.ts)
- [tests/boundary/process/browserRequestVerifierOwnership.test.ts](tests/boundary/process/browserRequestVerifierOwnership.test.ts)
- [tests/conformance/c/fixture.c](tests/conformance/c/fixture.c)
- [tests/conformance/objc/fixture.m](tests/conformance/objc/fixture.m)
- [tests/conformance/providers/ghidra/windowsCapabilities.test.ts](tests/conformance/providers/ghidra/windowsCapabilities.test.ts)
- [tests/conformance/providers/hopper/realHopperSearch.test.ts](tests/conformance/providers/hopper/realHopperSearch.test.ts)
- [tests/conformance/providers/hopper/realHopperSemantic.test.ts](tests/conformance/providers/hopper/realHopperSemantic.test.ts)
- [tests/fixtures/hopperBridgeFacadeProbe.py](tests/fixtures/hopperBridgeFacadeProbe.py)
- [tests/fixtures/javascriptArtifactBom.ts](tests/fixtures/javascriptArtifactBom.ts)
- [tests/fixtures/windows-native-inspection-failure.cc](tests/fixtures/windows-native-inspection-failure.cc)
- [tests/fixtures/windows/processBoundary.cc](tests/fixtures/windows/processBoundary.cc)

</details>



## Purpose and Scope

This section documents the end-to-end verification strategies used to ensure REA functions correctly when interacting with live provider instances (`HopperProvider`, `GhidraHeadlessLauncher`, `CdpBrowserProvider`, native UI helpers, and `WindowsNativeLoader`) and when distributed as a packed NPM artifact (`scripts/verify-package.mjs`) [scripts/verify-package.mjs:1-35](), [scripts/verify-real-browser.mjs:8-15](), [scripts/verify-real-hopper.mjs:1-17](), [scripts/verify-windows-native.mjs:28-36](). Unlike isolated unit tests, these verifiers exercise the full system stack, including native process spawning, IPC socket communication, platform-specific Node-API addons, and external configuration state machines.

---

## 1. Real-Provider End-to-End Verification

### 1.1. Hopper Verification (`scripts/verify-real-hopper.mjs`)

The `scripts/verify-real-hopper.mjs` script performs a full integration test by launching a real instance of Hopper Disassembler and executing the Model Context Protocol (MCP) server against actual binaries [scripts/verify-real-hopper.mjs:1-52]().

#### 1.1.1. Requirements and Setup
The verifier requires two distinct Mach-O binaries to test session transitions and target switching via environment variables:
*   `HOPPER_TARGET_PATH`: The primary binary for initial analysis.
*   `HOPPER_SECOND_TARGET_PATH`: A secondary binary used to verify that the session can close the first target and open another without leaking state.

The script snapshots existing Hopper processes before starting to ensure that cleanup routines only terminate instances spawned by the verifier run [scripts/verify-real-hopper.mjs:64-68]().

#### 1.1.2. Tool Exercise Sequence
The verifier connects to the MCP server via `StdioClientTransport` [scripts/verify-real-hopper.mjs:5-7]() and executes a sequence of validation steps:

| Step | Tool / Action | Purpose |
| :--- | :--- | :--- |
| 1 | `listTools` | Validates that all tools are exposed and conform to schema validators [scripts/lib/real-hopper-boundaries.mjs:34-53]() |
| 2 | `binary_session` | Confirms the server starts in a deterministic session state [scripts/verify-real-hopper.mjs:156-160]() |
| 3 | `open_binary` | Triggers `BridgeLauncher` injection of `hopper_bridge.py` into Hopper [scripts/verify-real-hopper.mjs:1-52]() |
| 4 | Metadata Tools | Calls `list_segments`, `binary_overview`, and document queries [scripts/verify-real-hopper.mjs:72-87]() |
| 5 | Analysis Tools | Resolves procedure addresses, calls `batch_decompile`, `analyze_function`, and xrefs [scripts/verify-real-hopper.mjs:89-215]() |
| 6 | Target Switch | Closes the first binary and opens `targetB` to ensure session isolation |

Sources:
* [scripts/verify-real-hopper.mjs:1-207]()
* [scripts/lib/real-hopper-boundaries.mjs:1-181]()

### 1.2. Ghidra Verification (`scripts/verify-real-ghidra.mjs`)

The `scripts/verify-real-ghidra.mjs` script verifies integration with a real Ghidra installation by compiling various C/assembly fixtures and executing analysis probes.

#### 1.2.1. Requirements and Setup
The script requires `GHIDRA_INSTALL_DIR` to point to an extracted Ghidra release. It validates version constraints and checks for host compiler binaries (`clang`, `lld`, `lld-link`) for cross-format testing. Fixtures such as `inventory.c`, `cross-format.c`, and `relative-switch.S` are compiled into debug binaries, stripped binaries, object files, and cross-compiled targets.

#### 1.2.2. Analysis Sequence
The verifier uses `GhidraHeadlessLauncher` and `GhidraClient` to perform session management, inventory extraction (`list_procedures`, `list_segments`, `list_strings`, `list_data_types`, `list_symbols`), and deep function analysis (`procedure_pseudo_code`, `procedure_assembly`, `analyze_function`, `xrefs`).

Sources:
* [scripts/verify-real-ghidra.mjs:1-545]()

### 1.3. Browser Verification (`scripts/verify-real-browser.mjs`)

The `scripts/verify-real-browser.mjs` script performs end-to-end verification of REA's browser observation capabilities using a real Chrome/Chromium instance [scripts/verify-real-browser.mjs:1-15]().

#### 1.3.1. Requirements and Setup
The script launches a headless Chrome/Chromium binary with remote debugging flags and a user data directory via `startRuntimeFixtureBrowser`, along with a local test web server [scripts/verify-real-browser.mjs:68-73](), [scripts/lib/browser-runtime-fixture-lifecycle.mjs:28-108]().

#### 1.3.2. CDP Observation and Scenarios
It utilizes `CdpBrowserProvider` to connect via the Chrome DevTools Protocol (CDP) endpoint [scripts/verify-real-browser.mjs:8-15](), [scripts/verify-real-browser.mjs:73-85]():
*   **Basic Page Inspection**: `inspectPage` captures network requests, storage keys, and DOM state while ensuring unselected secrets are redacted [scripts/verify-real-browser.mjs:86-113]().
*   **Detailed Inspection**: Tests `include_script_sources`, `include_accessibility_text`, `include_json_body_shapes`, and `include_websocket_shapes` [scripts/verify-real-browser.mjs:114-145]().
*   **Runtime & Scenario Execution**: Composes runtime execution monitoring, nested source-map resolution, and Playwright/Electron scenario verifications [scripts/verify-real-browser.mjs:30-54]().

Sources:
* [scripts/verify-real-browser.mjs:1-165]()
* [scripts/lib/browser-runtime-fixture-lifecycle.mjs:28-114]()

### 1.4. Native UI Verification (`scripts/verify-native-ui.mjs`)

The `scripts/verify-native-ui.mjs` script verifies REA's ability to observe and interact with native macOS UI elements. It compiles Swift UI helpers, builds a test application `.app` bundle, launches it, and acquires its process ID and window ID for accessibility tree queries.

Sources:
* [scripts/verify-native-ui.mjs]()

### 1.5. Windows Native Verification (`scripts/verify-windows-native.mjs`)

The `scripts/verify-windows-native.mjs` script validates REA's Windows x64 Node-API 8 addon (`native/windows/build/rea-windows-x64.node`) and private runtime boundaries on a real Windows x64 host [scripts/verify-windows-native.mjs:28-36](), [native/windows/README.md:1-5]().

#### 1.5.1. Requirements and Verification Controls
The verifier runs in an ordinary user context and asserts critical security and functional controls:
*   **Renamed Host Loader Compatibility**: Verifies that `WindowsNativeLoader` successfully imports and validates the native module even when the host executable is renamed [scripts/verify-windows-native.mjs:1-40]().
*   **Filesystem Security Boundaries**: Tests input admission against fixed local NTFS volumes [native/windows/src/filesystem.cc:17-40](), ensuring reparse points are inspected (`FILE_FLAG_OPEN_REPARSE_POINT`) and stable 128-bit file IDs, final handle paths, and volume serial numbers are verified [native/windows/src/filesystem.cc:102-123](), [native/windows/README.md:52-60]().
*   **Job Object Memory Limits**: Exercises `process_spawn` (`WindowsOwnedProcess`) with a Job Object and commit limit (`JOB_OBJECT_LIMIT_JOB_MEMORY`), draining completion port notifications to record `peakJobMemoryBytes` and sticky memory limit flags [scripts/verify-windows-native.mjs:24](), [src/windows/WindowsOwnedProcess.ts:35-43](), [native/windows/README.md:73-93]().

Sources:
* [scripts/verify-windows-native.mjs:1-159]()
* [native/windows/README.md:1-120]()
* [native/windows/src/filesystem.cc:1-123]()
* [src/windows/WindowsOwnedProcess.ts:1-168]()

---

## 2. Package Verification (`scripts/verify-package.mjs`)

The `scripts/verify-package.mjs` script ensures that the NPM artifact (`.tgz`) is self-contained, correctly structured, and functions in an isolated environment [scripts/verify-package.mjs:1-39](). It orchestrates the `verify-package` family of sub-verifiers [scripts/verify-package.mjs:8-23]().

### 2.1. Isolated Environment Construction
To prevent developer machine state mutation, the script creates a temporary workspace in `tmpdir()` [scripts/verify-package.mjs:38-39]() and invokes `verifyPackageEnvironment` to set up a controlled environment with mocked binaries and redirected configuration roots [scripts/verify-package.mjs:97-104]().

### 2.2. Sub-Verifier Modules Table

| Verifier Module / Script | Scope and Responsibility |
| :--- | :--- |
| `verify-package-pack.mjs` | Packs the repository into a `.tgz` archive and checks file inventory [scripts/verify-package.mjs:17](). |
| `verify-package-environment.mjs` | Establishes temporary HOME, mock CLI paths, and prefix directories [scripts/verify-package.mjs:12](). |
| `verify-package-install.mjs` | Installs the tarball into a local prefix and validates CLI binaries [scripts/verify-package.mjs:14](). |
| `verify-package-update.mjs` | Tests `rea update` upgrade maintenance within the isolated prefix [scripts/verify-package.mjs:15](). |
| `verify-package-mcp.mjs` & Startup Probes | Measures MCP startup times, module loading profiles, and tool exposure [scripts/verify-package.mjs:16](). |
| `verify-package-discovery.mjs` | Verifies provider and setup host discovery capabilities [scripts/verify-package.mjs:11](). |
| `verify-package-artifact.mjs` | Tests artifact extraction, inventory scanning, and Electron CLI commands [scripts/verify-package.mjs:9](). |
| `verify-package-managed.mjs` | Exercises managed (.NET / PE / CIL) analysis commands through the CLI [scripts/verify-package.mjs:21](). |
| `verify-package-unknown-provider.mjs` | Ensures graceful fallback presentation for unrecognized providers [scripts/verify-package.mjs:22](). |
| `verify-package-platform.mjs` | Validates platform-specific behaviors and error projections [scripts/verify-package.mjs:18](). |
| `verify-package-capabilities.mjs` | Checks capability inventory reporting and search command output [scripts/verify-package.mjs:10](). |
| `verify-package-evidence.mjs` | Tests evidence ledger import/export and comparison workflows [scripts/verify-package.mjs:13](). |
| `verify-package-setup.mjs` & Prompts | Tests `rea setup` idempotency, client configuration file mutation, and failure recovery [scripts/verify-package.mjs:8](). |

Sources:
* [scripts/verify-package.mjs:1-200]()
* [scripts/verify-package-pack.mjs:1-30]()

---

## 3. Implementation Data Flow and Architecture

### Diagram: Package Verification Orchestration
This diagram bridges Natural Language Space to Code Entity Space for package verification tasks defined in `scripts/verify-package.mjs`.

Title: "PackageVerificationOrchestration"
```mermaid
graph TD
    OS["OperatingSystem"] --> TMP["TemporaryWorkspace"]
    TMP --> VP["verifyPackageScript[verify-package.mjs]"]
    VP --> VPP["verifyPackagePack[verify-package-pack.mjs]"]
    VP --> VPE["verifyPackageEnvironment[verify-package-environment.mjs]"]
    VP --> VPI["verifyPackageInstall[verify-package-install.mjs]"]
    VP --> VPU["verifyPackageUpdate[verify-package-update.mjs]"]
    VP --> MSP["measureMcpStartup[mcp-startup-probe.mjs]"]
    VP --> VPS["verifyPackageSetup[verify-package-setup.mjs]"]
    VP --> VPM["verifyPackageMcp[verify-package-mcp.mjs]"]
    VPS --> RS["runSetup[Setup.ts]"]
    RS --> RD["runDoctor[Doctor.ts]"]
    RS --> SH["systemSetupHost[SetupHost.ts]"]
```

Sources:
* [scripts/verify-package.mjs:1-200]()
* [scripts/verify-package-pack.mjs:1-30]()

### Diagram: Real-Hopper Verification Flow
This diagram bridges Natural Language Space to Code Entity Space for Hopper integration verification.

Title: "RealHopperVerificationFlow"
```mermaid
graph TD
    V["RealHopperVerifier[verify-real-hopper.mjs]"] --> MC["ModelContextProtocolClient"]
    MC --> MS["McpServer[src/main.ts]"]
    MS --> BL["BridgeLauncher[BridgeLauncher.ts]"]
    BL --> HC["HopperClient[HopperClient.ts]"]
    HC --> PY["hopper_bridge.py"]
    PY --> HOP["HopperDisassemblerApplication"]
```

Sources:
* [scripts/verify-real-hopper.mjs:1-52]()
* [scripts/lib/real-hopper-boundaries.mjs:1-50]()

---

## 4. Bridge Truthfulness and Security Boundaries

A specific suite of tests ensures that analysis providers do not fabricate or simplify data in ways that mislead coding agents:
*   **CFG Successors**: Must use explicit unavailability indicators rather than returning empty arrays `[]` when control flow graph data is missing.
*   **Permissions**: Must return explicit provenance or tri-state representations for segment permissions that are not reported by the underlying API [scripts/lib/real-hopper-semantic.mjs:1-41]().
*   **Reference Kinds**: Must use raw containment and reference APIs without guessing classification kinds unless supported [scripts/lib/real-hopper-semantic.mjs:140-186]().

Sources:
* [scripts/lib/real-hopper-semantic.mjs:1-212]()

---

# Page: Analysis Efficiency Experiments and Evaluations

# Analysis Efficiency Experiments and Evaluations

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-timings.yml](.github/workflows/ci-timings.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/sqlite-runtime.yml](.github/workflows/sqlite-runtime.yml)
- [.nvmrc](.nvmrc)
- [docs/.vitepress/documentation.ts](docs/.vitepress/documentation.ts)
- [docs/README.md](docs/README.md)
- [docs/design/rea-limit-inventory.md](docs/design/rea-limit-inventory.md)
- [scripts/ci/job-timings-batch.mjs](scripts/ci/job-timings-batch.mjs)
- [scripts/ci/job-timings.mjs](scripts/ci/job-timings.mjs)
- [scripts/ci/plan.mjs](scripts/ci/plan.mjs)
- [scripts/ci/required.mjs](scripts/ci/required.mjs)
- [scripts/ci/scopes.mjs](scripts/ci/scopes.mjs)
- [scripts/ci/test-history.mjs](scripts/ci/test-history.mjs)
- [scripts/ci/test-report.mjs](scripts/ci/test-report.mjs)
- [scripts/ci/test-selection.d.mts](scripts/ci/test-selection.d.mts)
- [scripts/ci/test-selection.mjs](scripts/ci/test-selection.mjs)
- [scripts/ci/test-timing-reporter.mjs](scripts/ci/test-timing-reporter.mjs)
- [scripts/run-python-tests.py](scripts/run-python-tests.py)
- [scripts/verify/architecture-guards.mjs](scripts/verify/architecture-guards.mjs)
- [scripts/verify/rea-numeric-limits.d.mts](scripts/verify/rea-numeric-limits.d.mts)
- [scripts/verify/rea-numeric-limits.mjs](scripts/verify/rea-numeric-limits.mjs)
- [src/domain/numericLimitRegistry.test.ts](src/domain/numericLimitRegistry.test.ts)
- [src/domain/numericLimitRegistry.ts](src/domain/numericLimitRegistry.ts)
- [tests/boundary/filesystem/ciChangeScope.test.ts](tests/boundary/filesystem/ciChangeScope.test.ts)
- [tests/boundary/filesystem/ciJobTimingsBatch.test.ts](tests/boundary/filesystem/ciJobTimingsBatch.test.ts)
- [tests/boundary/filesystem/ciRequiredLanes.test.ts](tests/boundary/filesystem/ciRequiredLanes.test.ts)
- [tests/boundary/filesystem/ciTestHistory.test.ts](tests/boundary/filesystem/ciTestHistory.test.ts)
- [tests/boundary/filesystem/ciTestReports.test.ts](tests/boundary/filesystem/ciTestReports.test.ts)
- [tests/boundary/filesystem/staticTaskCache.test.ts](tests/boundary/filesystem/staticTaskCache.test.ts)
- [tests/boundary/process/numericLimitGuardPermission.test.ts](tests/boundary/process/numericLimitGuardPermission.test.ts)
- [tests/evaluation/ciTestSelection.test.ts](tests/evaluation/ciTestSelection.test.ts)
- [tests/evaluation/numericLimitCheck.test.ts](tests/evaluation/numericLimitCheck.test.ts)
- [tests/process-global/curatedWindowsLane.test.ts](tests/process-global/curatedWindowsLane.test.ts)
- [turbo.json](turbo.json)

</details>



The analysis efficiency and evaluation subsystem—housed across `scripts/verify/rea-numeric-limits.mjs`, `tests/evaluation/numericLimitCheck.test.ts`, and core test suites—quantifies REA's analysis effectiveness, resource consumption, token efficiency, and boundary compliance across diverse binaries, managed assemblies, JavaScript bundles, and system packages [scripts/verify/rea-numeric-limits.mjs:1-1046](), [tests/evaluation/numericLimitCheck.test.ts:1-523](). This page details the inventory of corpora, measurement harnesses, agent trial frameworks, numeric limit verification checks, and evaluation test suites that maintain REA's performance profile.

---

## Corpus Structure and Inventory

The analysis efficiency corpus defines benchmark binaries, packages, and structured assets used to evaluate parser throughput, resource ceilings, and memory efficiency under load.

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        numericLimits["scripts/verify/rea-numeric-limits.mjs"] --> numericRegistry["src/domain/numericLimitRegistry.ts"]
        numericLimits --> analysisSettings["src/domain/analysisSettingDefinitions.ts"]
        numericLimitTest["tests/evaluation/numericLimitCheck.test.ts"] --> numericLimits
    end

    subgraph "NaturalLanguageSpace"
        numericRegistry -->|"Defines restart/per-call limits"| limitPolicy["LimitPolicyValidation"]
        analysisSettings -->|"Tracks runtime adjustable limits"| runtimeSettings["RuntimeSettingUpdates"]
        numericLimitTest -->|"Asserts registry invariants"| staticSafety["StaticVerificationGates"]
    end
```

Sources: [scripts/verify/rea-numeric-limits.mjs:1-19](), [tests/evaluation/numericLimitCheck.test.ts:1-11](), [docs/design/rea-limit-inventory.md:1-15]()

---

## Numeric Limit Registry and Static Verification

Resource exhaustion and unbounded allocations are controlled via strict numeric limit registries and analysis setting definitions. The verification script `scripts/verify/rea-numeric-limits.mjs` parses TypeScript source files to discover environment variable reads (e.g., `process.env.REA_*`) and validate them against registered limits [scripts/verify/rea-numeric-limits.mjs:40-60]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        discoverUses["discoverNumericLimitUses"] --> tsSource["TypeScript Source Files"]
        parseRegistry["parseNumericLimitRegistry"] --> registryFile["src/domain/numericLimitRegistry.ts"]
        parseSettings["parseRuntimeSettingEnvironments"] --> settingDefs["src/domain/analysisSettingDefinitions.ts"]
        limitCheckTest["tests/evaluation/numericLimitCheck.test.ts"] --> discoverUses
    end

    subgraph "NaturalLanguageSpace"
        discoverUses -->|"Extracts env reads"| envMap["EnvironmentVariableMap"]
        parseRegistry -->|"Validates provenance"| extProvenance["ExternalReaderProvenance"]
        parseSettings -->|"Extracts runtime seeds"| activeSettings["ActiveSettingEnvironmentSeeds"]
    end
```

### Key Numeric Limit Functions

*   `discoverNumericLimitUses`: Scans source files using TypeScript AST parsing (`typescript6`) to locate direct environment reads of `REA_` limits while omitting comments, test suites, and declaration files [scripts/verify/rea-numeric-limits.mjs:67-193]().
*   `parseNumericLimitRegistry`: Parses structured declarations in `src/domain/numericLimitRegistry.ts` to ensure all restart-only limits carry valid update modes, policies, and provenance metadata [tests/evaluation/numericLimitCheck.test.ts:60-78]().
*   `parseRuntimeSettingEnvironments`: Extracts environment seeds declared within `ANALYSIS_SETTINGS` to verify that runtime-adjustable parameters comply with update mode requirements [tests/evaluation/numericLimitCheck.test.ts:14-24]().

Sources: [scripts/verify/rea-numeric-limits.mjs:1-1046](), [tests/evaluation/numericLimitCheck.test.ts:1-523](), [docs/design/rea-limit-inventory.md:1-45]()

---

## Measurement and Comparison Harnesses

Performance and resource utilization evaluations ensure that provider launchers, subprocess boundaries, and memory limits remain tightly bound. Resource ceilings are enforced via system limits and process wrappers [scripts/verify/architecture-guards.mjs:101-117]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        architectureGuards["scripts/verify/architecture-guards.mjs"] --> linuxLimits["src/process/LinuxResourceLimits.ts"]
        linuxLimits --> prlimitVector["prlimitArgumentVector"]
        evmoleProvider["src/evm/EvmoleInterfaceProvider.ts"] --> selectLimits["selectEvmWorkerLimits"]
    end

    subgraph "NaturalLanguageSpace"
        prlimitVector -->|"Enforces paired soft/hard CPU & memory limits"| processSafety["ProcessResourceIsolation"]
        selectLimits -->|"Applies lane-specific EVM ceilings"| workerSandbox["WorkerSandboxSafety"]
    end
```

### Resource Budgeting Mechanisms

*   `prlimitArgumentVector`: Generates strict core, address space, file size, and CPU time ceilings for subprocess execution, ensuring memory and runtime bounds cannot be bypassed [scripts/verify/architecture-guards.mjs:101-114]().
*   `BOUNDED_PRODUCER_LIMITS`: Centralizes resident input allowances and output buffers across native and interpreted analysis workers [scripts/verify/architecture-guards.mjs:141-149]().

Sources: [scripts/verify/architecture-guards.mjs:1-217](), [docs/design/rea-limit-inventory.md:60-120]()

---

## Agent Trial Scripts and Model Reviews

Agent evaluation frameworks measure how coding agents interact with REA's MCP server, tracking tool call success rates, multi-turn task completion duration, token consumption, and evidence citation compliance (`ev_[a-f0-9]{64}`) [docs/testing.md:8-13]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        ciPlan["scripts/ci/plan.mjs"] --> scopes["scripts/ci/scopes.mjs"]
        ciPlan --> testSelection["scripts/ci/test-selection.mjs"]
        ciChangeScopeTest["tests/boundary/filesystem/ciChangeScope.test.ts"] --> ciPlan
    end

    subgraph "NaturalLanguageSpace"
        scopes -->|"Classifies path modifications"| laneMapping["VerificationLaneMapping"]
        testSelection -->|"Optimizes test execution"| targetedRuns["TargetedTestSuites"]
        ciChangeScopeTest -->|"Asserts classification accuracy"| scopeInvariants["ScopeClassificationInvariants"]
    end
```

### Evaluation and CI Scope Coordination

*   `scripts/ci/plan.mjs`: Classifies changed files against verification lanes (`python`, `packet_capture`, `signal_recording`, `apple`, `reverse_tools`, `browser`, etc.) to determine whether fast or full qualification is required [scripts/ci/plan.mjs:47-189]().
*   `tests/boundary/filesystem/ciChangeScope.test.ts`: Validates that modified paths correctly trigger their corresponding test scopes and verification gates without excessive fanout [tests/boundary/filesystem/ciChangeScope.test.ts:106-147]().

Sources: [scripts/ci/plan.mjs:1-362](), [scripts/ci/scopes.mjs:1-743](), [tests/boundary/filesystem/ciChangeScope.test.ts:1-1939]()

---

## Automated Evaluation Test Suites

Automated test suites integrate regression checks for resource limits, tool contract compliance, and CI scope mapping directly into the Vitest runner [tests/evaluation/numericLimitCheck.test.ts:1-15](), [tests/boundary/filesystem/ciChangeScope.test.ts:1-50]().

```mermaid
graph TD
    subgraph "CodeEntitySpace"
        numericCheckTest["tests/evaluation/numericLimitCheck.test.ts"] --> numericLimitsModule["scripts/verify/rea-numeric-limits.mjs"]
        ciScopeTest["tests/boundary/filesystem/ciChangeScope.test.ts"] --> planModule["scripts/ci/plan.mjs"]
        ciRequiredLanesTest["tests/boundary/filesystem/ciRequiredLanes.test.ts"] --> workflowYaml[".github/workflows/ci.yml"]
    end

    subgraph "NaturalLanguageSpace"
        numericCheckTest -->|"Verifies env reads & registry consistency"| registryAssertion["RegistryAssertionSuite"]
        ciScopeTest -->|"Asserts precise scope mapping"| scopeAssertion["ScopeMappingSuite"]
        ciRequiredLanesTest -->|"Verifies job dependencies & artifact passing"| workflowAssertion["WorkflowIntegritySuite"]
    end
```

Sources: [tests/evaluation/numericLimitCheck.test.ts:1-20](), [tests/boundary/filesystem/ciChangeScope.test.ts:1-60](), [tests/boundary/filesystem/ciRequiredLanes.test.ts:1-40]()

---

# Page: CI/CD, Release and Website

# CI/CD, Release and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/ci-timings.yml](.github/workflows/ci-timings.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/pr-readiness.yml](.github/workflows/pr-readiness.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.github/workflows/sqlite-runtime.yml](.github/workflows/sqlite-runtime.yml)
- [.nvmrc](.nvmrc)
- [AGENTS.md](AGENTS.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [release-please-config.json](release-please-config.json)
- [scripts/ci/job-timings-batch.mjs](scripts/ci/job-timings-batch.mjs)
- [scripts/ci/job-timings.mjs](scripts/ci/job-timings.mjs)
- [scripts/ci/npm-release.d.mts](scripts/ci/npm-release.d.mts)
- [scripts/ci/npm-release.mjs](scripts/ci/npm-release.mjs)
- [scripts/ci/plan.mjs](scripts/ci/plan.mjs)
- [scripts/ci/pr-readiness.d.mts](scripts/ci/pr-readiness.d.mts)
- [scripts/ci/pr-readiness.mjs](scripts/ci/pr-readiness.mjs)
- [scripts/ci/release-recovery.mjs](scripts/ci/release-recovery.mjs)
- [scripts/ci/required.mjs](scripts/ci/required.mjs)
- [scripts/ci/scopes.mjs](scripts/ci/scopes.mjs)
- [scripts/ci/test-history.mjs](scripts/ci/test-history.mjs)
- [scripts/ci/test-report.mjs](scripts/ci/test-report.mjs)
- [scripts/ci/test-selection.d.mts](scripts/ci/test-selection.d.mts)
- [scripts/ci/test-selection.mjs](scripts/ci/test-selection.mjs)
- [scripts/ci/test-timing-reporter.mjs](scripts/ci/test-timing-reporter.mjs)
- [scripts/ci/verified-package.mjs](scripts/ci/verified-package.mjs)
- [scripts/lib/docs-facts.mjs](scripts/lib/docs-facts.mjs)
- [scripts/lib/release-checkpoint.mjs](scripts/lib/release-checkpoint.mjs)
- [scripts/release-npm-tag.mjs](scripts/release-npm-tag.mjs)
- [scripts/run-python-tests.py](scripts/run-python-tests.py)
- [scripts/verify-release-checkpoint.mjs](scripts/verify-release-checkpoint.mjs)
- [tests/boundary/filesystem/ciChangeScope.test.ts](tests/boundary/filesystem/ciChangeScope.test.ts)
- [tests/boundary/filesystem/ciJobTimingsBatch.test.ts](tests/boundary/filesystem/ciJobTimingsBatch.test.ts)
- [tests/boundary/filesystem/ciRequiredLanes.test.ts](tests/boundary/filesystem/ciRequiredLanes.test.ts)
- [tests/boundary/filesystem/ciTestHistory.test.ts](tests/boundary/filesystem/ciTestHistory.test.ts)
- [tests/boundary/filesystem/ciTestReports.test.ts](tests/boundary/filesystem/ciTestReports.test.ts)
- [tests/boundary/filesystem/ciVerifiedPackage.test.ts](tests/boundary/filesystem/ciVerifiedPackage.test.ts)
- [tests/boundary/filesystem/npmRelease.test.ts](tests/boundary/filesystem/npmRelease.test.ts)
- [tests/boundary/filesystem/prReadiness.test.ts](tests/boundary/filesystem/prReadiness.test.ts)
- [tests/boundary/filesystem/releaseCheckpoint.test.ts](tests/boundary/filesystem/releaseCheckpoint.test.ts)
- [tests/boundary/filesystem/releaseRecovery.test.ts](tests/boundary/filesystem/releaseRecovery.test.ts)
- [tests/boundary/filesystem/releaseWorkflow.test.ts](tests/boundary/filesystem/releaseWorkflow.test.ts)
- [tests/boundary/filesystem/staticTaskCache.test.ts](tests/boundary/filesystem/staticTaskCache.test.ts)
- [tests/conformance/releaseConfiguration.test.ts](tests/conformance/releaseConfiguration.test.ts)
- [tests/evaluation/ciTestSelection.test.ts](tests/evaluation/ciTestSelection.test.ts)
- [tests/process-global/curatedWindowsLane.test.ts](tests/process-global/curatedWindowsLane.test.ts)
- [tests/support/workflowGit.ts](tests/support/workflowGit.ts)
- [turbo.json](turbo.json)

</details>



This page provides a high-level overview of the repository automation pipelines, release tooling, and documentation infrastructure that ensure the quality and delivery of REA. REA utilizes GitHub Actions workflows [/.github/workflows/ci.yml:1-7](), Turborepo task caching, `release-please` versioning [/.github/workflows/release.yml:36-126](), and VitePress documentation (`docs/`) to manage development lifecycle tasks.

For detailed information, see the child pages:
- [CI Pipeline and Code Quality Gates](#9.1) — ci.yml job graph, turbo.json task caching, oxlint/knip/jscpd/scan-todos, husky hooks, module boundary checks.
- [Release Process](#9.2) — release-please config and manifest, conventional commits, CHANGELOG generation, npm publish, verify-published-package, README consistency.
- [Documentation Site and Website](#9.3) — docs/ VitePress site and guides, translated READMEs, website/public static site, prepare/verify website scripts and Pages workflows.

---

## CI Pipeline and Code Quality Gates

The Continuous Integration (CI) pipeline executes on every push and pull request to the `main` branch [/.github/workflows/ci.yml:4-7](). It classifies changes using `scripts/ci/plan.mjs` [scripts/ci/plan.mjs:1-10]() and executes targeted verification tasks managed by `turbo.json` [turbo.json:1-125]().

Static analysis leverages static tools and lint tasks configured in `package.json` such as `oxlint`, `knip`, `jscpd`, and source-todo scans [turbo.json:74-133](). For deep technical details on the job graph, test shards, static check reports, and module boundary checks, see [CI Pipeline and Code Quality Gates](#9.1).

Diagram: CI Pipeline and Code Entity Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["ChangeClassification"] --> B["StaticAnalysisGates"]
      B --> C["ParallelTestShards"]
      C --> D["BuildAndConformanceVerification"]
    end

    subgraph "Code Entity Space"
      E["scripts/ci/plan.mjs"] --> F["turbo.json"]
      F --> G["vitest.config.ts"]
      G --> H[".github/workflows/ci.yml"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
```
Sources: [/.github/workflows/ci.yml:33-110](), [turbo.json:1-125](), [scripts/ci/plan.mjs:1-10]()

---

## Release Process

REA automates version management and changelog generation using Google's `release-please` automation workflow combined with manifest tracking in `release-please-config.json` and release scripts like `scripts/release-proposal.mjs` [/.github/workflows/release.yml:36-120](), [scripts/release-proposal.mjs:1-50](). 

When pull requests merge into `main`, the release controller updates version fields, creates release tags, and triggers publication pipelines [/.github/workflows/release.yml:108-146](). For details on publishing packages to npm, verifying release checkpoints, and checking installed client binaries, see [Release Process](#9.2).

Diagram: Release Automation and Verification Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["ConventionalCommits"] --> B["ReleasePRGeneration"]
      B --> C["PackagePublication"]
      C --> D["PublishedCLIVerification"]
    end

    subgraph "Code Entity Space"
      E["release-please-config.json"] --> F[".github/workflows/release.yml"]
      F --> G["scripts/release-proposal.mjs"]
      G --> H["scripts/verify-release-checkpoint.mjs"]
    end

    A --- E
    B --- F
    C --- G
    D --- H
```
Sources: [/.github/workflows/release.yml:36-150](), [scripts/release-proposal.mjs:1-50]()

---

## Documentation Site and Website

REA maintains a VitePress-based documentation site inside `docs/` and static assets for marketing and guides under `website/` [turbo.json:143-177](). 

Documentation validation runs as part of CI checks to guarantee that API references, product catalog metadata, and guide files stay synchronized with core source contracts [turbo.json:143-177](), [scripts/ci/plan.mjs:1-10](). For details on the VitePress style guide, static asset generation, and Pages deployment workflows, see [Documentation Site and Website](#9.3).

Diagram: Documentation and Website Generation Mapping
```mermaid
graph TD
    subgraph "Natural Language Space"
      A["MarkdownSourceGuides"] --> B["VitePressSiteBuild"]
      B --> C["StaticWebsiteAssets"]
      C --> D["GitHubPagesDeployment"]
    end

    subgraph "Code Entity Space"
      E["docs/.vitepress/config.ts"] --> F["turbo.json"]
      F --> G["scripts/ci/plan.mjs"]
    end

    A --- E
    B --- F
    C --- G
    D --- G
```
Sources: [turbo.json:143-177](), [scripts/ci/plan.mjs:1-10]()

---

# Page: CI Pipeline and Code Quality Gates

# CI Pipeline and Code Quality Gates

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/ci-timings.yml](.github/workflows/ci-timings.yml)
- [.github/workflows/ci.yml](.github/workflows/ci.yml)
- [.github/workflows/sqlite-runtime.yml](.github/workflows/sqlite-runtime.yml)
- [.gitignore](.gitignore)
- [.nvmrc](.nvmrc)
- [scripts/ci/job-timings-batch.mjs](scripts/ci/job-timings-batch.mjs)
- [scripts/ci/job-timings.mjs](scripts/ci/job-timings.mjs)
- [scripts/ci/plan.mjs](scripts/ci/plan.mjs)
- [scripts/ci/required.mjs](scripts/ci/required.mjs)
- [scripts/ci/scopes.mjs](scripts/ci/scopes.mjs)
- [scripts/ci/test-history.mjs](scripts/ci/test-history.mjs)
- [scripts/ci/test-report.mjs](scripts/ci/test-report.mjs)
- [scripts/ci/test-selection.d.mts](scripts/ci/test-selection.d.mts)
- [scripts/ci/test-selection.mjs](scripts/ci/test-selection.mjs)
- [scripts/ci/test-timing-reporter.mjs](scripts/ci/test-timing-reporter.mjs)
- [scripts/generate-mcp-tool-catalog.mjs](scripts/generate-mcp-tool-catalog.mjs)
- [scripts/lib/test-projects.d.mts](scripts/lib/test-projects.d.mts)
- [scripts/lib/test-projects.mjs](scripts/lib/test-projects.mjs)
- [scripts/lint/index.mjs](scripts/lint/index.mjs)
- [scripts/lint/rules/no-shared-module-mock.d.mts](scripts/lint/rules/no-shared-module-mock.d.mts)
- [scripts/lint/rules/no-shared-module-mock.mjs](scripts/lint/rules/no-shared-module-mock.mjs)
- [scripts/run-python-tests.py](scripts/run-python-tests.py)
- [tests/boundary/filesystem/ciChangeScope.test.ts](tests/boundary/filesystem/ciChangeScope.test.ts)
- [tests/boundary/filesystem/ciJobTimingsBatch.test.ts](tests/boundary/filesystem/ciJobTimingsBatch.test.ts)
- [tests/boundary/filesystem/ciRequiredLanes.test.ts](tests/boundary/filesystem/ciRequiredLanes.test.ts)
- [tests/boundary/filesystem/ciTestHistory.test.ts](tests/boundary/filesystem/ciTestHistory.test.ts)
- [tests/boundary/filesystem/ciTestProjects.test.ts](tests/boundary/filesystem/ciTestProjects.test.ts)
- [tests/boundary/filesystem/ciTestReports.test.ts](tests/boundary/filesystem/ciTestReports.test.ts)
- [tests/boundary/filesystem/staticTaskCache.test.ts](tests/boundary/filesystem/staticTaskCache.test.ts)
- [tests/evaluation/ciTestSelection.test.ts](tests/evaluation/ciTestSelection.test.ts)
- [tests/process-global/curatedWindowsLane.test.ts](tests/process-global/curatedWindowsLane.test.ts)
- [tests/process-global/directAnalysisStatFailure.test.ts](tests/process-global/directAnalysisStatFailure.test.ts)
- [tsconfig.build.json](tsconfig.build.json)
- [tsconfig.json](tsconfig.json)
- [turbo.json](turbo.json)
- [vitest.config.ts](vitest.config.ts)

</details>



This page documents the Continuous Integration (CI) pipeline architecture, change classification logic, Turborepo task caching strategies, static analysis tools (`oxlint`, `knip`, `jscpd`, `scan-todos`), Vitest project isolation policies, module boundary enforcement, and local quality hooks used in the REA codebase.

Sources: [.github/workflows/ci.yml:1-146](), [scripts/ci/plan.mjs:1-131](), [turbo.json:1-142]()

## Pipeline Architecture and Change Classification

The CI pipeline runs via GitHub Actions on every push, pull request, and scheduled cron event [.github/workflows/ci.yml:1-11](). To optimize resource consumption, `scripts/ci/plan.mjs` classifies changes against defined verification lanes in `scripts/ci/scopes.mjs` [.github/workflows/ci.yml:105-133](), [scripts/ci/scopes.mjs:20-161](). Concurrency groups prevent redundant runs by canceling obsolete pull request builds [.github/workflows/ci.yml:31-38]().

### CI Job Graph & Code Entity Space

The following diagram maps the CI workflow stages and orchestration scripts to their respective source entities.

**CI Pipeline Orchestration Graph**
```mermaid
graph TD
    PR[""PullRequestPushEvent""] --> Changes[""ClassifyChanges: scripts/ci/plan.mjs""]
    Changes --> Scopes[""ScopeDefinitions: scripts/ci/scopes.mjs""]
    
    Changes -- ""codeChanges"" --> Static[""StaticChecks: .github/workflows/ci.yml""]
    Changes -- ""codeChanges"" --> Build[""BuildPackage: npm run build:cached""]
    Changes -- ""docsChanges"" --> Docs[""DocumentationCheck: docs:check""]

    Static --> Typecheck[""TypeScriptTypecheck: tsconfig.json""]
    Static --> Lint[""Oxlint: .oxlintrc.json""]
    Static --> Knip[""DeadCode: knip.json""]
    Static --> Jscpd[""CodeDuplication: .jscpd.json""]
    Static --> ScanTodos[""TechDebt: scripts/scan-todos.mjs""]

    Build --> TestShards[""TestShards: vitest.config.ts""]
    TestShards --> Conformance[""ConformanceSuite""]
    TestShards --> WindowsNative[""WindowsNativeVerification""]
    TestShards --> PackageE2E[""PackageVerification""]

    subgraph ""VerificationLanes""
        Scopes
        Typecheck
        Lint
        Knip
        Jscpd
        ScanTodos
    end
```
Sources: [.github/workflows/ci.yml:51-146](), [scripts/ci/plan.mjs:1-131](), [scripts/ci/scopes.mjs:20-161]()

## CI Job Details

### Pre-merge and Change Classification Jobs
*   **Classify changes (`changes`)**: Analyzes git diffs between the merge base and head revision using `scripts/ci/plan.mjs` to output workflow flags (`code`, `reverse_tools`, `python`, `package`, `apple`, `readiness`, `browser`, etc.) [.github/workflows/ci.yml:52-90](), [scripts/ci/plan.mjs:67-163]().
*   **Static checks (`static`)**: Enforces code style, type safety, dead code elimination, and dependency hygiene before executing runtime tests [.github/workflows/ci.yml:135-146]().

### Build and Test Shards
*   **Build (`build`)**: Compiles the runtime environment via `npm run build:cached`, caching outputs through Turborepo [.github/workflows/ci.yml:112](), [turbo.json:13-35]().
*   **Test Shards (`test`)**: Vitest executes domain, service, adapter, composition, and boundary suites across parallel shards configured in `vitest.config.ts` [vitest.config.ts:1-180]().

Sources: [.github/workflows/ci.yml:52-146](), [scripts/ci/plan.mjs:1-131](), [vitest.config.ts:1-180]()

## Turborepo Task Caching

Turborepo orchestrates build and test tasks, leveraging configuration from `turbo.json`. Input hashes determine whether cached outputs in `dist/` or test artifacts can be reused without re-execution.

```json
{
  "$schema": "https://turborepo.dev/schema.json",
  "cacheMaxAge": "7d",
  "cacheMaxSize": "500MB",
  "globalDependencies": [".nvmrc", ".npmrc"],
  "tasks": {
    "compile": {
      "dependsOn": ["metadata:check"],
      "inputs": [
        "package.json",
        "package-lock.json",
        "scripts/run-turbo.mjs",
        "scripts/run-typescript.mjs",
        "src/**/*.{cts,mts,ts,tsx}",
        "!src/**/*.test.ts",
        "!src/**/*.fixture.ts",
        "tsconfig.json",
        "tsconfig.build.json"
      ],
      "outputs": ["dist/**"]
    }
  }
}
```

Sources: [turbo.json:1-35]()

## Static Analysis and Quality Gates

The static analysis suite enforces strict compliance across multiple dimensions:
*   **Oxlint (`.oxlintrc.json`)**: Performs high-performance linting, checking for floating promises, incorrect type bindings, and structural anti-patterns.
*   **Knip (`knip.json`)**: Detects unreferenced files, unused exports, and dead dependencies across `src/`, `tests/`, and `scripts/` [turbo.json:94-113]().
*   **JSCPD (`.jscpd.json`)**: Scans for copy-paste code patterns to restrict structural duplication below required thresholds [turbo.json:114-125]().
*   **Tech Debt Scanner (`scripts/scan-todos.mjs`)**: Inventories and monitors `TODO` and `FIXME` technical debt markers [turbo.json:126-133]().

Sources: [turbo.json:74-133]()

## Test Execution Strategy and Vitest Projects

Test execution is divided into source projects and built projects as defined in `scripts/lib/test-projects.mjs` and orchestrated by `vitest.config.ts`.

### Test Project Ownership

```mermaid
graph TD
    VitestConfig[""vitest.config.ts""] --> TestProjects[""scripts/lib/test-projects.mjs""]
    
    TestProjects --> SourceProjects[""SOURCE_TEST_PROJECTS""]
    TestProjects --> BuiltProjects[""BUILT_TEST_PROJECTS""]

    SourceProjects --> Domain[""domain: src/{contracts,domain}/**/*.test.ts""]
    SourceProjects --> Services[""services: src/application/**/*.test.ts""]
    SourceProjects --> Adapters[""adapters: src/**/*.test.ts""]
    SourceProjects --> Composition[""composition: tests/composition/**/*.test.ts""]

    BuiltProjects --> Boundary[""boundary: tests/boundary/**/*.test.ts""]
    BuiltProjects --> CliBoundary[""cli-boundary: tests/boundary/cli/**/*.test.ts""]
    BuiltProjects --> ProcessBoundary[""process-boundary: tests/boundary/process/**/*.test.ts""]
    BuiltProjects --> McpBoundary[""mcp-boundary: tests/boundary/mcp/**/*.test.ts""]
    BuiltProjects --> Acceptance[""acceptance: tests/acceptance/**/*.test.ts""]
```
Sources: [vitest.config.ts:1-132](), [scripts/lib/test-projects.mjs:1-87]()

## Module Boundary Enforcement and Pre-commit Hooks

REA enforces strict architectural separation to prevent unauthorized cross-layer imports (e.g., preventing domain code from depending on application or server layers) via module boundary tests. Local development quality gates utilize Husky and `lint-staged` to execute automated checks before commits and pushes are finalized.

### Module Boundary Enforcement Architecture

```mermaid
graph TD
    Domain[""src/domain/""]
    Contracts[""src/contracts/""]
    Providers[""src/hopper/ /src/ghidra/""]
    Application[""src/application/""]
    Composition[""src/composition/""]
    Server[""src/server/""]
    CLI[""src/cli.ts""]

    subgraph ""PermittedImports""
        Domain --> Contracts
        Contracts --> Application
        Providers --> Application
        Composition --> Providers
        Application --> Server
        Application --> CLI
    end

    subgraph ""ForbiddenBoundaries""
        Application --X Domain
        Server --X Application
        Providers --X Domain
        CLI --X Application
    end
```
Sources: [scripts/lib/test-projects.mjs:1-87](), [tests/boundary/filesystem/ciChangeScope.test.ts:1-60]()

---

# Page: Release Process

# Release Process

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/pull_request_template.md](.github/pull_request_template.md)
- [.github/workflows/pr-readiness.yml](.github/workflows/pr-readiness.yml)
- [.github/workflows/release.yml](.github/workflows/release.yml)
- [.release-please-manifest.json](.release-please-manifest.json)
- [AGENTS.md](AGENTS.md)
- [CHANGELOG.md](CHANGELOG.md)
- [CONTRIBUTING.md](CONTRIBUTING.md)
- [README.md](README.md)
- [package-lock.json](package-lock.json)
- [package.json](package.json)
- [release-please-config.json](release-please-config.json)
- [scripts/ci/npm-release.d.mts](scripts/ci/npm-release.d.mts)
- [scripts/ci/npm-release.mjs](scripts/ci/npm-release.mjs)
- [scripts/ci/pr-readiness.d.mts](scripts/ci/pr-readiness.d.mts)
- [scripts/ci/pr-readiness.mjs](scripts/ci/pr-readiness.mjs)
- [scripts/ci/release-recovery.mjs](scripts/ci/release-recovery.mjs)
- [scripts/ci/verified-package.mjs](scripts/ci/verified-package.mjs)
- [scripts/lib/docs-facts.mjs](scripts/lib/docs-facts.mjs)
- [scripts/lib/release-checkpoint.mjs](scripts/lib/release-checkpoint.mjs)
- [scripts/release-npm-tag.mjs](scripts/release-npm-tag.mjs)
- [scripts/verify-release-checkpoint.mjs](scripts/verify-release-checkpoint.mjs)
- [server.json](server.json)
- [src/generatedPackageMetadata.ts](src/generatedPackageMetadata.ts)
- [tests/boundary/filesystem/ciVerifiedPackage.test.ts](tests/boundary/filesystem/ciVerifiedPackage.test.ts)
- [tests/boundary/filesystem/npmRelease.test.ts](tests/boundary/filesystem/npmRelease.test.ts)
- [tests/boundary/filesystem/prReadiness.test.ts](tests/boundary/filesystem/prReadiness.test.ts)
- [tests/boundary/filesystem/releaseCheckpoint.test.ts](tests/boundary/filesystem/releaseCheckpoint.test.ts)
- [tests/boundary/filesystem/releaseRecovery.test.ts](tests/boundary/filesystem/releaseRecovery.test.ts)
- [tests/boundary/filesystem/releaseWorkflow.test.ts](tests/boundary/filesystem/releaseWorkflow.test.ts)
- [tests/conformance/releaseConfiguration.test.ts](tests/conformance/releaseConfiguration.test.ts)
- [tests/support/workflowGit.ts](tests/support/workflowGit.ts)

</details>



REA utilizes an automated release workflow powered by **release-please**, custom release proposal controllers, and rigorous pre-publication verification gates. This system manages versioning, generates changelogs from Conventional Commits, builds Windows native controls, rehearses package installation, and handles publishing to the npm and MCP registries.

Sources: [package.json:1-48](), [.release-please-manifest.json:1-3](), [.github/workflows/release.yml:1-35]()

## Automated Versioning Workflow and Release Proposal

The release process is divided into version management via Pull Request generation (`release-proposal`) and an automated publication lifecycle triggered upon merging the Release PR (`merged-release`).

### Stage 1: Release Proposal Generation
When changes are pushed to `main`, the `release-proposal` job in `.github/workflows/release.yml` triggers [.github/workflows/release.yml:36-39](). It checks for finalized release notes, executes `scripts/release-proposal.mjs` [.github/workflows/release.yml:106](), and interacts with release management controllers. 

1.  **Manifest and Metadata Update**: It updates the version in `.release-please-manifest.json` [.release-please-manifest.json:1-3](), `package.json` [package.json:1-4](), and coordinates version sync with `src/generatedPackageMetadata.ts` [src/generatedPackageMetadata.ts:1-10]().
2.  **Changelog Generation**: It updates `CHANGELOG.md` by grouping commits into categories based on their conventional type [CHANGELOG.md:1-30]().
3.  **Pull Request**: It opens or updates the release PR on GitHub.

```mermaid
graph TD
    subgraph "ReleaseProposalPipeline"
        PushMain["PushToMain [.github/workflows/release.yml:36]"] --> CheckEditorial["script:editorial [.github/workflows/release.yml:44]"]
        CheckEditorial --> RunProposal["node scripts/release-proposal.mjs [.github/workflows/release.yml:106]"]
        RunProposal --> UpdateManifest[".release-please-manifest.json [.release-please-manifest.json:1-3]"]
        UpdateManifest --> UpdatePackage["package.json [package.json:1-4]"]
        UpdatePackage --> UpdateMetadata["src/generatedPackageMetadata.ts [src/generatedPackageMetadata.ts:1-10]"]
        UpdateMetadata --> UpdateChangelog["CHANGELOG.md [CHANGELOG.md:1-30]"]
        UpdateChangelog --> OpenPR["OpenOrUpdateReleasePR [.github/workflows/release.yml:37]"]
    end
```
Sources: [.release-please-manifest.json:1-3](), [package.json:1-4](), [.github/workflows/release.yml:36-107](), [src/generatedPackageMetadata.ts:1-10](), [CHANGELOG.md:1-30]()

### Stage 2: Publication and Rehearsal
Once the Release PR is merged into `main`, the `merged-release` job validates the merge commit and checkpoint ancestry via `scripts/verify-release-checkpoint.mjs` [.github/workflows/release.yml:136-146](). 

1.  **Full CI Qualification**: Before any registry publication, the release run executes full CI qualification at the exact revision, including portable providers and all native host checks.
2.  **Package Rehearsal**: A separate runner installs the retained tarball into an empty prefix with dependency lifecycle scripts disabled, exercising CLI help/discovery and the real stdio MCP catalog/session contract.
3.  **Minimal Publisher**: The publisher downloads the original qualified archive and manifest, validates digests using Node built-ins, and invokes `npm publish --ignore-scripts` against the official registry.
4.  **MCP Registry Publication**: A post-publication verification job verifies registry bytes and tags, then publishes `server.json` to the MCP Registry [server.json:1-30]().

Sources: [.github/workflows/release.yml:108-153](), [server.json:1-30]()

## Conventional Commits and Release Notes Tooling

Versioning semantics and changelog generation rely strictly on the Conventional Commits specification. The `release:notes` script (`node scripts/release-notes.mjs`) manages release notes formatting [package.json:120]().

| Commit Type | Changelog Section | SemVer Impact |
| :--- | :--- | :--- |
| `feat` | Features | Minor (0.x.0) |
| `fix` | Bug Fixes | Patch (0.0.x) |
| `perf` | Performance Improvements | Patch (0.0.x) |
| `refactor` | Code Refactoring | Patch (0.0.x) |
| `docs` | Documentation | Patch (0.0.x) |
| `ci` | Continuous Integration | Patch (0.0.x) |
| `test` | Tests | Patch (0.0.x) |
| `chore` | (Hidden) | Patch (0.0.x) |

Any commit containing `BREAKING CHANGE` in the footer or a `!` after the type (e.g., `feat!:`) triggers a Major version bump.

Sources: [CHANGELOG.md:1-30](), [package.json:120]()

## Verification, Package Rehearsal, and Release Configuration Tests

Before a release is finalized, code artifacts undergo verification via specialized scripts and boundary test suites.

### Package Verification and Canary Execution
The verification scripts (`scripts/ci/verified-package.mjs`) perform isolated smoke tests on npm tarballs.

1.  **Workspace Isolation**: Creates a temporary directory using `mkdtemp()` with an isolated `HOME` and `PATH` [tests/boundary/filesystem/releaseWorkflow.test.ts:9-10]().
2.  **Canary Installation**: Installs the candidate package and exercises CLI help, entrypoint discovery, and the update workflow.
3.  **Artifact Integrity**: Confirms absence of unauthorized build junk or bytecode leakage.

```mermaid
graph TD
    subgraph "VerificationAndCanaryPipeline"
    StartVerify["scripts/ci/verified-package.mjs"] --> MakeTemp["mkdtemp() workspace [tests/boundary/filesystem/releaseWorkflow.test.ts:9]"]
    MakeTemp --> InstallCanary["installCanaryPackage()"]
    InstallCanary --> VerifyCLI["verifyInstalledCanaryPackage()"]
    VerifyCLI --> VerifyUpdate["verifyPublishedUpdate()"]
    VerifyUpdate --> CleanupWorkspace["rm -rf workspace [tests/boundary/filesystem/releaseWorkflow.test.ts:9]"]
    end
```
Sources: [tests/boundary/filesystem/releaseWorkflow.test.ts:9-10]()

### Release Workflow and Configuration Tests
Boundary tests such as `tests/boundary/filesystem/releaseWorkflow.test.ts` parse and validate `.github/workflows/release.yml` to guarantee workflow integrity, step ordering, and job constraints [tests/boundary/filesystem/releaseWorkflow.test.ts:32-64]().

*   **Version Synchronization**: Asserts that `package.json` version matches `src/generatedPackageMetadata.ts` (`PACKAGE_METADATA.version`) and `.release-please-manifest.json` [package.json:1-4](), [.release-please-manifest.json:1-3](), [src/generatedPackageMetadata.ts:1-10]().
*   **Workflow Constraints**: Validates concurrency groups, source validation steps, and phase inputs in release automation [tests/boundary/filesystem/releaseWorkflow.test.ts:66-101]().

Sources: [tests/boundary/filesystem/releaseWorkflow.test.ts:32-150](), [package.json:1-4](), [.release-please-manifest.json:1-3](), [src/generatedPackageMetadata.ts:1-10]()

## Maintainer Release Checklist

Maintainers overseeing REA releases should observe the following checklist:

1.  **Review Conventional Commits**: Ensure recent commits adhere to prefix conventions (`feat`, `fix`, etc.) for correct SemVer computation.
2.  **Verify CI Status**: Confirm that all required CI workflows and static quality gates pass on `main`.
3.  **Inspect Release PR**: Review generated changes in `CHANGELOG.md` [CHANGELOG.md:1-30]() and manifest updates.
4.  **Local Smoke Test**: Execute verification tasks locally if manual pre-flight validation is required.
5.  **Merge Release PR**: Merging triggers the automated publication pipeline.
6.  **Verify npm and MCP Registry**: Confirm successful distribution using `npm view rea-agents version` and verify MCP metadata alignment in `server.json` [server.json:1-30]().

Sources: [.release-please-manifest.json:1-3](), [package.json:1-48](), [CHANGELOG.md:1-30](), [server.json:1-30]()

---

# Page: Documentation Site and Website

# Documentation Site and Website

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.github/workflows/website-pages.yml](.github/workflows/website-pages.yml)
- [docs/.vitepress/documentation.ts](docs/.vitepress/documentation.ts)
- [docs/README.md](docs/README.md)
- [docs/design/rea-limit-inventory.md](docs/design/rea-limit-inventory.md)
- [scripts/verify/architecture-guards.mjs](scripts/verify/architecture-guards.mjs)
- [scripts/verify/rea-numeric-limits.d.mts](scripts/verify/rea-numeric-limits.d.mts)
- [scripts/verify/rea-numeric-limits.mjs](scripts/verify/rea-numeric-limits.mjs)
- [src/domain/numericLimitRegistry.test.ts](src/domain/numericLimitRegistry.test.ts)
- [src/domain/numericLimitRegistry.ts](src/domain/numericLimitRegistry.ts)
- [tests/boundary/process/numericLimitGuardPermission.test.ts](tests/boundary/process/numericLimitGuardPermission.test.ts)
- [tests/evaluation/numericLimitCheck.test.ts](tests/evaluation/numericLimitCheck.test.ts)
- [website/AGENTS.md](website/AGENTS.md)
- [website/README.md](website/README.md)
- [website/evidence/calculator-and-dino.md](website/evidence/calculator-and-dino.md)
- [website/evidence/dx-ball-sound-pan.md](website/evidence/dx-ball-sound-pan.md)
- [website/evidence/touhou-reconstruction-method.md](website/evidence/touhou-reconstruction-method.md)
- [website/figures.md](website/figures.md)
- [website/public/assets/dino-demo.js](website/public/assets/dino-demo.js)
- [website/public/assets/dino-speed.js](website/public/assets/dino-speed.js)
- [website/public/assets/favicon.svg](website/public/assets/favicon.svg)
- [website/public/assets/figures/analyst-thinking.svg](website/public/assets/figures/analyst-thinking.svg)
- [website/public/assets/figures/rea-investigation-flow.svg](website/public/assets/figures/rea-investigation-flow.svg)
- [website/public/assets/home.js](website/public/assets/home.js)
- [website/public/assets/licenses/dinosaur.txt](website/public/assets/licenses/dinosaur.txt)
- [website/public/assets/social-card.svg](website/public/assets/social-card.svg)
- [website/public/assets/styles.css](website/public/assets/styles.css)
- [website/public/blog/index.html](website/public/blog/index.html)
- [website/public/blog/touhou-reconstruction/index.html](website/public/blog/touhou-reconstruction/index.html)
- [website/public/get-started/index.html](website/public/get-started/index.html)
- [website/public/guides/browser/index.html](website/public/guides/browser/index.html)
- [website/public/guides/index.html](website/public/guides/index.html)
- [website/public/guides/javascript/index.html](website/public/guides/javascript/index.html)
- [website/public/guides/native/index.html](website/public/guides/native/index.html)
- [website/public/index.html](website/public/index.html)
- [website/public/showcase/dx-ball/index.html](website/public/showcase/dx-ball/index.html)
- [website/public/showcase/index.html](website/public/showcase/index.html)
- [website/public/showcase/notion/index.html](website/public/showcase/notion/index.html)
- [website/public/showcase/th04/index.html](website/public/showcase/th04/index.html)
- [website/style-guide.md](website/style-guide.md)

</details>



This page details the implementation, structure, and automation workflows for REA's documentation and publishing tiers: the VitePress-based developer documentation (`docs/`) and the zero-dependency static marketing website and case study platform (`website/`). It covers site organization, gettext localization catalogs, translated README ecosystems, style guidelines, vector figures, Python management scripts, GitHub Pages deployment workflows, alongside notes on third-party assets, native Windows components, and licenses.

---

## 1. Documentation Site (VitePress)

The developer and user guide documentation for REA is maintained using VitePress, providing structured references for installation, architecture, and CLI usage.

### Configuration and Structure

The VitePress configuration is managed in `docs/.vitepress/config.ts` [docs/.vitepress/config.ts](). This file establishes site branding, top-level navigation, sidebar groupings, and Markdown parsing rules. The primary entry point is `docs/index.md` [docs/index.md](), alongside setup and installation guides [docs/installation.md]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      A["VitePressDeveloperDocs"]
    end
    subgraph "CodeEntitySpace"
      B["docs/.vitepress/config.ts"]
      C["docs/index.md"]
      D["docs/installation.md"]
    end
    A --> B
    A --> C
    A --> D
```
*Diagram: Association of VitePress documentation sources with configuration code entities.*

Sources:
- `docs/.vitepress/config.ts`
- `docs/index.md`
- `docs/installation.md`

---

## 2. Public Static Website and Locales

The public-facing website located in `website/` is a static publishing platform designed for showcases, guides, and get-started workflows (`website/public/`) [website/README.md:7-10](). It uses plain HTML, CSS, and minimal vanilla JavaScript without any frontend framework, build-time bundlers, or npm dependencies for client assets [website/README.md:10-15]().

### Content and Localization

English source pages reside in `website/public/`, while translations are maintained as standard GNU gettext PO catalogs in `website/locales/` [website/README.md:7-10](). The build aggregates these into language-specific subdirectories under `website/_site/`, ensuring language switching requires no client-side JavaScript execution [website/README.md:14-15]().

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      E["EnglishSourcePages"]
      F["GettextTranslationCatalogs"]
    end
    subgraph "CodeEntitySpace"
      G["website/public/index.html"]
      H["website/locales/"]
      I["scripts/website.py"]
      J["website/_site/"]
    end
    E --> G
    F --> H
    G --> I
    H --> I
    I --> J
```
*Diagram: Mapping translation catalogs and static templates to build output entities via `scripts/website.py`.*

Sources:
- `website/README.md`
- `website/public/index.html`

---

## 3. Style Guide, Figures, and Sharing Assets

The website maintains a strict design and writing standard defined in `website/style-guide.md` [website/style-guide.md]() and `website/figures.md` [website/figures.md]().

### Writing Principles and Visuals

- **Clarity First**: Every page focuses on a single concrete question, evidence from an authentic inspection, and a functional next step [website/style-guide.md:7-10]().
- **SVG Figures**: Explanatory diagrams (such as investigation flows, sound-panning calculations, and bullet-ring formulas) are authored as self-contained SVG assets in `website/public/assets/figures/` [website/figures.md:11-17]().
- **Sharing Cards**: Social sharing previews like `website/public/assets/social-card.svg` are rendered to PNG at build time via CairoSVG [website/README.md:34-41]().

Sources:
- `website/style-guide.md`
- `website/figures.md`
- `website/README.md`

---

## 4. Translated README Ecosystems

REA maintains an extensive set of translated README files under `docs/readme/` (e.g., `README_id.md` [docs/readme/README_id.md](), `README_it.md` [docs/readme/README_it.md](), `README_ja.md` [docs/readme/README_ja.md](), etc.) to support global contributors and developers. These localized documents mirror the primary repository README structure while providing regional links to the public website editions (`https://rea.tools/<lang>/`) and npm distribution badges.

```mermaid
graph TD
    subgraph "NaturalLanguageSpace"
      K["GlobalReadmeTranslations"]
    end
    subgraph "CodeEntitySpace"
      L["docs/readme/README_id.md"]
      M["docs/readme/README_it.md"]
      N["docs/readme/README_ja.md"]
    end
    K --> L
    K --> M
    K --> N
```
*Diagram: Mapping multi-language README variants to their respective markdown files under `docs/readme/`.*

Sources:
- `docs/readme/README_id.md`
- `docs/readme/README_it.md`
- `docs/readme/README_ja.md`

---

## 5. Python Automation and Build Scripts

Management of the static site, template synchronization, translation extraction, and local serving are handled by Python scripts inside `scripts/` driven by `scripts/website.py` [website/README.md:28-33]().

### Local Preview Setup

Developers can spin up a local preview server by initializing a local Python virtual environment and executing the website management script [website/README.md:25-29]():

```sh
python3 -m venv website/.venv
source website/.venv/bin/activate
python3 -m pip install -r website/requirements.txt
python3 scripts/website.py serve
```

The script orchestrates synchronization of partial templates (`templates/header.html.tmpl`, `templates/footer.html.tmpl`) into individual HTML pages, extracts localization strings, and validates links [website/README.md:85-94]().

Sources:
- `website/README.md`
- `website/public/assets/styles.css`

---

## 6. Third-Party Assets, Native Windows Notes, and Licenses

The repository includes third-party fixtures and standalone educational demonstrations, such as the dinosaur runner speed reconstruction (`website/public/assets/dino-demo.js`, `website/public/assets/dino-speed.js`), accompanied by their respective attribution notices and licenses stored under `website/public/assets/licenses/` [website/public/assets/licenses/dinosaur.txt]().

### Native Windows Integration and Build Notes

The native Windows companion layer (`native/windows/`) builds a Node-API 8 addon (`rea-windows-x64.node`) using MinGW-w64 from a Linux host environment [native/windows/README.md:3-14](). The loader checks package versions, ABIs, Node-API compatibility, PE architecture, and SHA-256 digests prior to granting execution authority [native/windows/README.md:8-10](). Strict input admission ensures absolute local NTFS drive paths are enforced and reparse points are safely guarded [native/windows/src/filesystem.cc:17-62](). Verification scripts such as `scripts/verify-windows-native.mjs` [scripts/verify-windows-native.mjs:1-31]() validate process boundaries, access control lists, and memory limit job objects.

### Deployment Workflows

GitHub Actions workflows such as `.github/workflows/website-pages.yml` manage automated validation, static site generation, and publication to GitHub Pages.

Sources:
- `website/public/assets/dino-speed.js`
- `website/public/assets/licenses/dinosaur.txt`
- `native/windows/README.md`
- `native/windows/src/filesystem.cc`
- `scripts/verify-windows-native.mjs`
- `.github/workflows/website-pages.yml`

---

# Page: Glossary

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.agents/skills/reverse-engineer-anything/SKILL.md](.agents/skills/reverse-engineer-anything/SKILL.md)
- [.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md](.agents/skills/reverse-engineer-anything/references/native-and-artifacts.md)
- [docs/.vitepress/config.ts](docs/.vitepress/config.ts)
- [docs/guides/native/ntfs-metadata.md](docs/guides/native/ntfs-metadata.md)
- [docs/index.md](docs/index.md)
- [docs/specs/native/ntfs-mft/plan.md](docs/specs/native/ntfs-mft/plan.md)
- [docs/specs/native/ntfs-mft/spec.md](docs/specs/native/ntfs-mft/spec.md)
- [docs/specs/native/ntfs-mft/tasks.md](docs/specs/native/ntfs-mft/tasks.md)
- [docs/user-visible-errors.csv](docs/user-visible-errors.csv)
- [docs/verification/ntfs-journal-paging-2026-11-11.md](docs/verification/ntfs-journal-paging-2026-11-11.md)
- [docs/verification/ntfs-metadata-2026-11-11.md](docs/verification/ntfs-metadata-2026-11-11.md)
- [install.sh](install.sh)
- [scripts/lib/catalog-builders.mjs](scripts/lib/catalog-builders.mjs)
- [scripts/lib/catalog-core.mjs](scripts/lib/catalog-core.mjs)
- [src/application/CapabilityInventory.test.ts](src/application/CapabilityInventory.test.ts)
- [src/application/CapabilityInventory.ts](src/application/CapabilityInventory.ts)
- [src/application/binary/BinarySessionPort.ts](src/application/binary/BinarySessionPort.ts)
- [src/application/ntfs/NtfsJournalCache.ts](src/application/ntfs/NtfsJournalCache.ts)
- [src/application/ntfs/NtfsJournalPaging.test.ts](src/application/ntfs/NtfsJournalPaging.test.ts)
- [src/application/ntfs/NtfsJournalService.test.ts](src/application/ntfs/NtfsJournalService.test.ts)
- [src/application/ntfs/NtfsJournalService.ts](src/application/ntfs/NtfsJournalService.ts)
- [src/artifacts/NtfsMftArtifactReader.test.ts](src/artifacts/NtfsMftArtifactReader.test.ts)
- [src/artifacts/NtfsMftArtifactReader.ts](src/artifacts/NtfsMftArtifactReader.ts)
- [src/artifacts/artifactFormats.test.ts](src/artifacts/artifactFormats.test.ts)
- [src/artifacts/artifactFormats.ts](src/artifacts/artifactFormats.ts)
- [src/catalogIdentity.ts](src/catalogIdentity.ts)
- [src/cli/ntfsJournalCommand.ts](src/cli/ntfsJournalCommand.ts)
- [src/cliCommandNames.ts](src/cliCommandNames.ts)
- [src/contracts/ntfsJournalToolContracts.ts](src/contracts/ntfsJournalToolContracts.ts)
- [src/contracts/toolContracts.ts](src/contracts/toolContracts.ts)
- [src/contracts/toolEffects.test.ts](src/contracts/toolEffects.test.ts)
- [src/contracts/toolEffects.ts](src/contracts/toolEffects.ts)
- [src/domain/analysisErrorBase.ts](src/domain/analysisErrorBase.ts)
- [src/domain/analysisErrorCore.ts](src/domain/analysisErrorCore.ts)
- [src/domain/analysisErrorPresentation.ts](src/domain/analysisErrorPresentation.ts)
- [src/domain/analysisErrorProjection.test.ts](src/domain/analysisErrorProjection.test.ts)
- [src/domain/analysisErrorProjection.ts](src/domain/analysisErrorProjection.ts)
- [src/domain/artifactFormatMetadata.ts](src/domain/artifactFormatMetadata.ts)
- [src/domain/artifactOperationError.ts](src/domain/artifactOperationError.ts)
- [src/domain/evidenceErrors.ts](src/domain/evidenceErrors.ts)
- [src/domain/explicitSensitiveFailure.test.ts](src/domain/explicitSensitiveFailure.test.ts)
- [src/domain/explicitSensitiveFailure.ts](src/domain/explicitSensitiveFailure.ts)
- [src/domain/runtimeVersion.test.ts](src/domain/runtimeVersion.test.ts)
- [src/domain/runtimeVersion.ts](src/domain/runtimeVersion.ts)
- [src/domain/windows/ntfsJournalCorrelation.test.ts](src/domain/windows/ntfsJournalCorrelation.test.ts)
- [src/domain/windows/ntfsJournalCorrelation.ts](src/domain/windows/ntfsJournalCorrelation.ts)
- [src/domain/windows/ntfsJournalQuery.ts](src/domain/windows/ntfsJournalQuery.ts)
- [src/domain/windows/ntfsJournalTimeline.test.ts](src/domain/windows/ntfsJournalTimeline.test.ts)
- [src/domain/windows/ntfsJournalTimeline.ts](src/domain/windows/ntfsJournalTimeline.ts)
- [src/domain/windows/ntfsMft.test.ts](src/domain/windows/ntfsMft.test.ts)
- [src/domain/windows/ntfsMft.ts](src/domain/windows/ntfsMft.ts)
- [src/domain/windows/ntfsMftAttributes.test.ts](src/domain/windows/ntfsMftAttributes.test.ts)
- [src/domain/windows/ntfsMftAttributes.ts](src/domain/windows/ntfsMftAttributes.ts)
- [src/domain/windows/ntfsMftExtensions.test.ts](src/domain/windows/ntfsMftExtensions.test.ts)
- [src/domain/windows/ntfsUsnJournal.test.ts](src/domain/windows/ntfsUsnJournal.test.ts)
- [src/domain/windows/ntfsUsnJournal.ts](src/domain/windows/ntfsUsnJournal.ts)
- [src/providers/AnalysisClientFailure.test.ts](src/providers/AnalysisClientFailure.test.ts)
- [src/providers/AnalysisClientFailure.ts](src/providers/AnalysisClientFailure.ts)
- [src/server/createServer.ts](src/server/createServer.ts)
- [src/server/mcpClientMetadata.ts](src/server/mcpClientMetadata.ts)
- [src/server/registerSessionStatusTool.ts](src/server/registerSessionStatusTool.ts)
- [src/server/registerSessionTools.ts](src/server/registerSessionTools.ts)
- [src/server/sessionAvailabilityPolicy.ts](src/server/sessionAvailabilityPolicy.ts)
- [tests/boundary/filesystem/installScript.test.ts](tests/boundary/filesystem/installScript.test.ts)
- [tests/boundary/mcp/clientCapabilities.test.ts](tests/boundary/mcp/clientCapabilities.test.ts)
- [tests/boundary/mcp/ntfsJournal.test.ts](tests/boundary/mcp/ntfsJournal.test.ts)
- [tests/boundary/mcp/ntfsMftAdmission.test.ts](tests/boundary/mcp/ntfsMftAdmission.test.ts)
- [tests/boundary/mcp/serverIdentity.test.ts](tests/boundary/mcp/serverIdentity.test.ts)
- [tests/boundary/mcp/sessionMcp.test.ts](tests/boundary/mcp/sessionMcp.test.ts)
- [tests/fixtures/ntfsMftExtension.ts](tests/fixtures/ntfsMftExtension.ts)

</details>



## Purpose and Scope
This page defines the technical terms, abbreviations, and domain concepts used throughout the REA codebase. It serves as a comprehensive reference for engineers to understand how high-level reverse engineering abstractions map to specific modules, classes, and data flows within the codebase.

## Core System Terms

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **REA** | Reverse Engineer Anything. The overarching project name, a local-only CLI + MCP server for analyzing native binaries, managed assemblies, JavaScript/Electron apps, browsers, Android packages, and firmware. | `[package.json:1-10]()` |
| **MCP** | Model Context Protocol. The standard REA uses to expose its tools and resources to AI coding agents like Claude Code, Cursor, and Codex. | `[package.json:20-30]`, `[src/server/createServer.ts:1-50]()` |
| **Evidence** | Structured data representing observations, inferences, and limitations from an analysis session. Core part of REA's epistemic verification model. | `[src/domain/analysisErrorBase.ts:125-146]()` |
| **Unknown** | A specific record or classification indicating an epistemic gap in knowledge, missing symbol, or unresolvable aspect of a target analysis. | `[src/domain/analysisErrorProjection.test.ts:121-138]()` |
| **BYO provider** | "Bring Your Own" provider model where REA interacts with user-supplied external analysis engines (e.g., Ghidra, IDA, JADX, Binwalk, Unblob) via dedicated bridges. | `[src/application/CapabilityInventory.ts:45-56]()` |
| **ToolContract** | The formal definition of an MCP tool, declaring its schema metadata, operations, input parameters, and output groups. | `[src/contracts/toolContracts.ts:1-30]()` |
| **ToolEffects** | Annotations and side-effect declarations on `ToolContract` definitions specifying whether an operation mutates state, executes processes, or requires sessions. | `[src/contracts/toolEffects.ts:1-22]()` |
| **BinaryTarget** | A validated local file path (Executable, Mach-O, ELF, PE) or database container that REA targets for session analysis. | `[src/application/CapabilityInventory.ts:60-68]()` |
| **AnalysisSnapshot** | A cached representation or persistent snapshot of analysis results for a binary target, enabling rapid retrieval and comparison across runs. | `[src/domain/analysisErrorBase.ts:7-8]()` |
| **Obligation Ledger** | A record tracking outstanding verification tasks, required implementations, or claim coverage during reconstruction and differential analysis. | `[src/application/CapabilityInventory.ts:48-52]()` |
| **CDP** | Chrome DevTools Protocol. Used by REA for browser observation, DOM inspection, storage analysis, and dynamic web application instrumentation. | `[src/server/createServer.ts:64-74]()` |
| **ASAR** | Atom Shell Archive. A simple concatenative archive format used by Electron applications to bundle application JavaScript and assets. | `[.agents/skills/reverse-engineer-anything/SKILL.md:86-87]()` |
| **CIL/PE** | Common Intermediate Language (CIL) bytecode inside Portable Executable (PE) containers for .NET applications analyzed by REA's managed providers. | `[src/server/createServer.ts:27-31]()` |
| **NativeAOT** | Native Ahead-of-Time compilation for .NET assemblies compiling CIL directly to native machine code, analyzed via native-managed boundaries. | `[src/server/createServer.ts:41-43]()` |
| **JADX** | A DEX-to-Java decompiler engine integrated via bytecode bridges for static analysis of Android APK packages. | `[src/server/createServer.ts:87-94]()` |
| **Binwalk/Unblob** | Command-line extraction and scanning tools integrated for firmware image unpacking and embedded filesystem region identification. | `[src/application/CapabilityInventory.ts:88-90]()` |
| **$MFT / USN journal** | NTFS Master File Table and Update Sequence Number journal parsers for offline Windows filesystem forensics and metadata extraction. | `[src/domain/windows/ntfsMft.ts:1-45]()`, `[src/artifacts/NtfsMftArtifactReader.ts:1-10]()` |
| **Conformance Trust Gate** | Testing framework verification mechanism ensuring analysis engine output consistency against a corpus of known conformance binaries. | `[src/application/CapabilityInventory.ts:45-52]()` |
| **Skill** | Packaged agent workflow instructions and capabilities supplied to coding agents to guide interaction with REA tools. | `[.agents/skills/reverse-engineer-anything/SKILL.md:1-10]()` |
| **Product Catalog Digest** | A cryptographic hash or identifier generated from the active MCP tool catalog, used for version verification and client capability caching. | `[src/server/createServer.ts:51-53]()` |
| **Agent Environment** | Packaged state bundle (`AgentEnv`) built from network captures or browser scenarios used to serve tool calls and agent evaluation environments. | `[.agents/skills/reverse-engineer-anything/SKILL.md:3-5]()` |

Sources: `[package.json:1-30]`, `[src/server/createServer.ts:1-112]`, `[.agents/skills/reverse-engineer-anything/SKILL.md:1-10]`, `[src/application/CapabilityInventory.ts:24-118]`, `[src/domain/windows/ntfsMft.ts:1-45]`, `[src/artifacts/NtfsMftArtifactReader.ts:1-10]`

## Technical Concepts & Implementation

### 1. Binary Target Resolution and Natural Language Mapping
To bridge natural language or file path strings supplied by operators/agents to concrete code entities, REA executes target resolution workflows.

Diagram: Natural Language to Code Entity Space - Binary Target Resolution
```mermaid
graph TD
    UserQuery[""AgentNaturalLanguageRequest""] --> CLI[""scripts/rea.mjs""]
    CLI --> Parser[""parseBinaryTarget()""]
    Parser --> Bundle[""resolveAppBundleResourceRoot()""]
    Bundle --> Header[""resolveSessionTarget()""]
    Header --> Target[""BinaryTarget""]

    subgraph "Code Entities"
        CLI["scripts/rea.mjs:1-44"]
        Parser["src/application/BinaryTargetResolver.ts:1-35"]
        Bundle["src/application/AppBundleExecutable.ts:1-30"]
        Header["src/application/binary/BinarySessionOpen.ts:1-45"]
    end
```
Sources: `[src/application/BinaryTargetResolver.ts:1-35]`, `[src/application/AppBundleExecutable.ts:1-30]`, `[src/application/binary/BinarySessionOpen.ts:1-45]`

### 2. Capability Inventory and Tool Classification
REA dynamically constructs capability inventories by evaluating active provider policies against registered tool contracts.

Diagram: Natural Language to Code Entity Space - Capability Inventory Evaluation
```mermaid
graph TD
    CapabilityPolicy[""AvailabilityPolicy""] --> Inventory[""buildCapabilityInventory()""]
    Inventory --> Contracts[""TOOL_CONTRACTS""]
    Contracts --> Server[""createServer()""]
    Server --> MCP[""EvidenceMcpServer""]

    subgraph "Code Entities"
        Inventory["src/application/CapabilityInventory.ts:90-142"]
        Contracts["src/contracts/toolContracts.ts:38-76"]
        Server["src/server/createServer.ts:1-112"]
        MCP["src/server/EvidenceMcpServer.ts:1-50"]
    end
```
Sources: `[src/application/CapabilityInventory.ts:90-142]`, `[src/contracts/toolContracts.ts:38-76]`, `[src/server/createServer.ts:1-112]`, `[src/server/EvidenceMcpServer.ts:1-50]`

## Domain Vocabulary

### Analysis Entities and Procedures
*   **Procedure**: A discrete function or routine identified by analysis providers during native binary parsing. `[src/contracts/toolOutputSchemaGroups.ts:39-41]()`
*   **Xref (Cross-reference)**: A recorded connection between instructions, addresses, or data symbols within a binary layout. `[src/contracts/toolOutputSchemaGroups.ts:36-39]()`
*   **Segment/Section**: Logical subdivisions of binary executables (e.g., text, data, bss) tracked across binary layouts. `[src/contracts/toolOutputSchemaGroups.ts:114-118]()`

### Error Algebra and Validation
*   **AnalysisError**: Structured error representation projected across domain operations for robust client recovery and agent remediation. `[src/domain/analysisErrorBase.ts:162-168]()`
*   **EvidenceIntegrityMismatch**: Validation failure returned when retained evidence references or digests cannot be cryptographically verified against the active session. `[src/domain/analysisErrorProjection.test.ts:140-160]()`

Sources: `[src/contracts/toolOutputSchemaGroups.ts:36-118]`, `[src/domain/analysisErrorBase.ts:162-168]`, `[src/domain/analysisErrorProjection.test.ts:140-160]`