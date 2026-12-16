<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · extra page Launcher Architecture and Policies · fetched 2026-11-26 -->

# Launcher Architecture and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/cmd_launcher_test.go](cmd/cmd_launcher_test.go)
- [cmd/launch/account.go](cmd/launch/account.go)
- [cmd/launch/codex_app_restore_test.go](cmd/launch/codex_app_restore_test.go)
- [cmd/launch/command_test.go](cmd/launch/command_test.go)
- [cmd/launch/integrations_test.go](cmd/launch/integrations_test.go)
- [cmd/launch/launch.go](cmd/launch/launch.go)
- [cmd/launch/launch_test.go](cmd/launch/launch_test.go)
- [cmd/launch/model_inventory.go](cmd/launch/model_inventory.go)
- [cmd/launch/models.go](cmd/launch/models.go)
- [cmd/launch/pi.go](cmd/launch/pi.go)
- [cmd/launch/pi_catalog_test.go](cmd/launch/pi_catalog_test.go)
- [cmd/launch/pi_launch_selection_test.go](cmd/launch/pi_launch_selection_test.go)
- [cmd/launch/pi_test.go](cmd/launch/pi_test.go)
- [cmd/launch/registry.go](cmd/launch/registry.go)
- [cmd/launch/selector_hooks.go](cmd/launch/selector_hooks.go)

</details>



## Purpose and Scope
This document details the internal architecture and policies of the `cmd/launch` package in Ollama. It covers the integration specifications registry, core execution and configuration interfaces (`Runner`, `Editor`, `ManagedSingleModel`, `ManagedModelListConfigurer`, `ManagedAutodiscoveryIntegration`), execution control via `LaunchPolicy`, model resolution and auto-pull mechanisms, cloud authentication flows (`AccountState` / `Whoami`), deprecated model handling, and local configuration persistence.

---

## 1. Integration Specs Registry and Core Interfaces

Ollama’s launcher manages third-party and native coding tools through a centralized integration registry defined in `cmd/launch/registry.go`. Each integration is described by an `IntegrationSpec` containing metadata, installation checkers (`IntegrationInstallSpec`), and execution interfaces (`Runner`, `Editor`, or managed single-model structures) [cmd/launch/registry.go:12-27]().

### Core Integration Interfaces
The launcher defines narrow Go interfaces in `cmd/launch/launch.go` to support diverse integration architectures:
*   `Runner`: Executes an integration directly with a selected model, model metadata slice, and extra arguments [cmd/launch/launch.go:145-148]().
*   `Editor`: Modifies configuration files for integrations that manage their own model inventory [cmd/launch/launch.go:151-155]().
*   `ManagedSingleModel`: Manages integrations (such as Hermes) that select a single primary model via the launcher while retaining independent onboarding and discovery logic [cmd/launch/launch.go:162-167]().
*   `ManagedModelListConfigurer`: Allows managed integrations to receive the launcher's complete model list while preserving a primary selection [cmd/launch/launch.go:169-173]().
*   `ManagedAutodiscoveryIntegration`: For integrations that discover models autonomously without launcher intervention [cmd/launch/launch.go:177-183]().

Diagram: Integration Lookup and Interface Execution Flow
```mermaid
graph TD
    UserSelection["UserSelection"] --> LookupIntegration["LookupIntegration() in cmd/launch/registry.go"]
    LookupIntegration --> IntegrationSpec["IntegrationSpec in cmd/launch/registry.go"]
    IntegrationSpec --> CheckInstalled["Install.CheckInstalled()"]
    CheckInstalled -->|Installed| InterfaceType{InterfaceType}
    InterfaceType -->|Runner| Run["Runner.Run(model string, models []LaunchModel, args []string) in cmd/launch/launch.go"]
    InterfaceType -->|Editor| Edit["Editor.Edit(models []LaunchModel) in cmd/launch/launch.go"]
    InterfaceType -->|ManagedSingleModel| Configure["ManagedSingleModel.Configure(model string) in cmd/launch/launch.go"]
```
Sources: [cmd/launch/launch.go:145-183](), [cmd/launch/registry.go:12-27]()

---

## 2. Launch Policies, Confirmation, and Missing Model Handling

Launch execution behavior is strictly governed by `LaunchPolicy`, which controls prompt confirmations (`LaunchConfirmMode`) and missing local model handling (`LaunchMissingModelMode`) [cmd/launch/launch.go:80-84]().

### Launch Policy Modes
*   **Confirmation Modes (`LaunchConfirmMode`)**:
    *   `LaunchConfirmPrompt`: Interactively prompts the user via `ConfirmPrompt` [cmd/launch/launch.go:59](), [cmd/launch/selector_hooks.go:94-110]().
    *   `LaunchConfirmAutoApprove`: Automatically approves prompts (equivalent to `--yes`) [cmd/launch/launch.go:61](), [cmd/launch/launch.go:93]().
    *   `LaunchConfirmRequireYes`: Fails non-interactive flows unless `--yes` is specified [cmd/launch/launch.go:64](), [cmd/launch/launch.go:97]().
*   **Missing Model Modes (`LaunchMissingModelMode`)**:
    *   `LaunchMissingModelPromptToPull`: Prompts the user before downloading a missing local model [cmd/launch/launch.go:71]().
    *   `LaunchMissingModelAutoPull`: Automatically pulls missing models [cmd/launch/launch.go:74]().
    *   `LaunchMissingModelFail`: Errors out immediately if a model is missing locally [cmd/launch/launch.go:76]().

Diagram: Launch Policy Resolution and Confirmation Gate
```mermaid
graph TD
    CLICommand["LaunchCmd / TUI Launch"] --> PolicyFunc["defaultLaunchPolicy(interactive bool, yes bool) in cmd/launch/launch.go"]
    PolicyFunc --> CheckPolicy{PolicyType}
    CheckPolicy -->|"--yes flag"| AutoApprove["LaunchConfirmAutoApprove / LaunchMissingModelAutoPull"]
    CheckPolicy -->|"!interactive"| RequireYes["LaunchConfirmRequireYes / LaunchMissingModelFail"]
    CheckPolicy -->|Default| PromptUser["LaunchConfirmPrompt / LaunchMissingModelPromptToPull"]
    PromptUser --> ConfirmPrompt["ConfirmPrompt(prompt string) in cmd/launch/selector_hooks.go"]
```
Sources: [cmd/launch/launch.go:55-101](), [cmd/launch/selector_hooks.go:94-110]()

---

## 3. Model Resolution, Auto-Pull, and Cloud Auth (`AccountState`)

When an integration requests a model, the launcher resolves its metadata, verifies local presence, and validates cloud credentials if a cloud-backed model is selected [cmd/launch/models.go:173-185]().

### Authentication and Account State
Cloud models (suffixed with `:cloud` or managed via Ollama Cloud) require an active session verified through `api.Client.Whoami` [cmd/launch/account.go:106-121](). 
*   `ensureAuth` scans selected models for cloud tags and invokes `ensureCloudAuth` if necessary [cmd/launch/models.go:173-185]().
*   `StartAccountStatePrefetch` and `launchAccountState` manage background account state checks and plan requirements [cmd/launch/account.go:41-60](), [cmd/launch/account.go:101-121]().

Diagram: Cloud Model Authentication and Account Verification Flow
```mermaid
graph TD
    ResolveModel["resolveRunModels() in cmd/launch/launch.go"] --> CheckCloudModel{IsCloudModel}
    CheckCloudModel -->|Yes| EnsureAuth["ensureAuth() in cmd/launch/models.go"]
    EnsureAuth --> WhoamiCall["api.Client.Whoami(ctx) in api/client.go"]
    WhoamiCall -->|Unauthenticated| RunSignIn["DefaultSignIn() in cmd/launch/selector_hooks.go"]
    WhoamiCall -->|Authenticated| ProceedExecution["Proceed to Execution"]
    CheckCloudModel -->|No| LocalInventory["Check Local Inventory / Auto-Pull"]
```
Sources: [cmd/launch/models.go:173-185](), [cmd/launch/account.go:41-121]()

---

## 4. Config Persistence and Integration Migration

The launcher persists user configurations and model selections using the `cmd/config` package [cmd/launch/integrations_test.go:107-129](). 

*   **Config Storage**: Integration settings (such as chosen models and onboarding flags) are stored locally in configuration files managed by `config.SaveIntegration` [cmd/launch/integrations_test.go:109]().
*   **Legacy Aliases**: The launcher handles historical renames seamlessly. For instance, legacy `codex-app` or `codex-desktop` launch configurations are automatically migrated to the canonical `chatgpt` integration namespace upon loading [cmd/launch/integrations_test.go:107-129]().

Diagram: Stored Integration Configuration Migration
```mermaid
graph LR
    Load["loadStoredIntegrationConfig()"] --> CheckLegacy{LegacyName}
    CheckLegacy -->|codex-app/codex-desktop| Migrate["Migrate to chatgpt Config"]
    CheckLegacy -->|Canonical| Read["Read config.json"]
    Migrate --> Save["config.SaveIntegration()"]
    Read --> Return["Return IntegrationConfig"]
    Save --> Return
```
Sources: [cmd/launch/integrations_test.go:107-129]()

---

## 5. Deprecated Models Handling

The deprecated models module maintains mappings and warnings for legacy or deprecated model identifiers encountered during resolution (see unit test coverage in `cmd/launch/integrations_test.go`). When a user references an obsolete model name, the launcher emits deprecation warnings and suggests modern equivalents where applicable.

Sources: [cmd/launch/integrations_test.go:1-2184]()

---

