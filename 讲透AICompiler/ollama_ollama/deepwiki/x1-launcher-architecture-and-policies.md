<!-- source: DeepWiki mcp.deepwiki.com · repo ollama/ollama · extra page Launcher Architecture and Policies · fetched 2026-11-17 -->

# Launcher Architecture and Policies

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [cmd/launch/account.go](cmd/launch/account.go)
- [cmd/launch/command_test.go](cmd/launch/command_test.go)
- [cmd/launch/integrations_test.go](cmd/launch/integrations_test.go)
- [cmd/launch/launch.go](cmd/launch/launch.go)
- [cmd/launch/launch_test.go](cmd/launch/launch_test.go)
- [cmd/launch/models.go](cmd/launch/models.go)
- [cmd/launch/registry.go](cmd/launch/registry.go)
- [cmd/launch/selector_hooks.go](cmd/launch/selector_hooks.go)
- [cmd/launch/spinner.go](cmd/launch/spinner.go)
- [cmd/tui/selector.go](cmd/tui/selector.go)
- [cmd/tui/selector_test.go](cmd/tui/selector_test.go)
- [cmd/tui/signin.go](cmd/tui/signin.go)
- [cmd/tui/signin_test.go](cmd/tui/signin_test.go)
- [cmd/tui/spinner.go](cmd/tui/spinner.go)
- [cmd/tui/tui.go](cmd/tui/tui.go)
- [cmd/tui/tui_test.go](cmd/tui/tui_test.go)

</details>



## Purpose and Scope
This document details the internal architecture and policies of the `cmd/launch` package in Ollama. It covers the integration specifications registry, core execution and configuration interfaces (`Runner`, `Editor`, `ManagedSingleModel`), execution control via `LaunchPolicy`, model resolution and auto-pull mechanisms, cloud authentication flows (`OAuth` / `Whoami`), deprecated model handling, and local configuration persistence.

---

## 1. Integration Specs Registry and Core Interfaces

Ollama’s launcher manages third-party and native coding tools through a centralized integration registry defined in `cmd/launch/registry.go`. Each integration is described by an `IntegrationSpec` containing metadata, installation checkers (`IntegrationInstallSpec`), and execution interfaces (`Runner`, `Editor`, or managed single-model structures) [cmd/launch/registry.go:12-27]().

### Core Integration Interfaces
The launcher defines narrow Go interfaces in `cmd/launch/launch.go` to support diverse integration architectures:
*   `Runner`: Executes an integration directly with a selected model, model metadata slice, and extra arguments [cmd/launch/launch.go:144-147]().
*   `Editor`: Modifies configuration files for integrations that manage their own model inventory [cmd/launch/launch.go:149-154]().
*   `ManagedSingleModel`: Manages integrations (such as Hermes) that select a single primary model via the launcher while retaining independent onboarding and discovery logic [cmd/launch/launch.go:161-166]().
*   `ManagedModelListConfigurer`: Allows managed integrations to receive the launcher's complete model list while preserving a primary selection [cmd/launch/launch.go:168-172]().
*   `ManagedAutodiscoveryIntegration`: For integrations that discover models autonomously without launcher intervention [cmd/launch/launch.go:176-182]().

```mermaid
graph TD
    UserSelection["User Selection"] --> LookupIntegration["LookupIntegration() in cmd/launch/registry.go"]
    LookupIntegration --> IntegrationSpec["IntegrationSpec in cmd/launch/registry.go"]
    IntegrationSpec --> CheckInstalled["Install.CheckInstalled()"]
    CheckInstalled -->|Installed| InterfaceType{Interface Type}
    InterfaceType -->|Runner| Run["Runner.Run(model string, models []LaunchModel, args []string) in cmd/launch/launch.go"]
    InterfaceType -->|Editor| Edit["Editor.Edit(models []LaunchModel) in cmd/launch/launch.go"]
    InterfaceType -->|ManagedSingleModel| Configure["ManagedSingleModel.Configure(model string) in cmd/launch/launch.go"]
```
Sources: [cmd/launch/launch.go:144-188](), [cmd/launch/registry.go:12-27]()

---

## 2. Launch Policies, Confirmation, and Missing Model Handling

Launch execution behavior is strictly governed by `LaunchPolicy`, which controls prompt confirmations (`LaunchConfirmMode`) and missing local model handling (`LaunchMissingModelMode`) [cmd/launch/launch.go:78-82]().

### Launch Policy Modes
*   **Confirmation Modes (`LaunchConfirmMode`)**:
    *   `LaunchConfirmPrompt`: Interactively prompts the user via `ConfirmPrompt` [cmd/launch/launch.go:58](), [cmd/launch/selector_hooks.go:93-109]().
    *   `LaunchConfirmAutoApprove`: Automatically approves prompts (equivalent to `--yes`) [cmd/launch/launch.go:60](), [cmd/launch/launch.go:92]().
    *   `LaunchConfirmRequireYes`: Fails non-interactive flows unless `--yes` is specified [cmd/launch/launch.go:63](), [cmd/launch/launch.go:96]().
*   **Missing Model Modes (`LaunchMissingModelMode`)**:
    *   `LaunchMissingModelPromptToPull`: Prompts the user before downloading a missing local model [cmd/launch/launch.go:70]().
    *   `LaunchMissingModelAutoPull`: Automatically pulls missing models [cmd/launch/launch.go:73]().
    *   `LaunchMissingModelFail`: Errors out immediately if a model is missing locally [cmd/launch/launch.go:75]().

```mermaid
graph TD
    CLICommand["LaunchCmd / TUI Launch"] --> PolicyFunc["defaultLaunchPolicy(interactive bool, yes bool) in cmd/launch/launch.go"]
    PolicyFunc --> CheckPolicy{Policy Type}
    CheckPolicy -->|"--yes flag"| AutoApprove["LaunchConfirmAutoApprove / LaunchMissingModelAutoPull"]
    CheckPolicy -->|"!interactive"| RequireYes["LaunchConfirmRequireYes / LaunchMissingModelFail"]
    CheckPolicy -->|Default| PromptUser["LaunchConfirmPrompt / LaunchMissingModelPromptToPull"]
    PromptUser --> ConfirmPrompt["ConfirmPrompt(prompt string) in cmd/launch/selector_hooks.go"]
```
Sources: [cmd/launch/launch.go:55-100](), [cmd/launch/selector_hooks.go:93-109]()

---

## 3. Model Resolution, Auto-Pull, and Cloud Auth

When an integration requests a model, the launcher resolves its metadata, verifies local presence, and validates cloud credentials if a cloud-backed model is selected [cmd/launch/models.go:173-184]().

### Authentication and Cloud Integration
Cloud models (suffixed with `:cloud` or managed via Ollama Cloud) require an active session verified through `api.Client.Whoami` [cmd/tui/signin.go:113-125](). 
*   `ensureAuth` scans selected models for cloud tags and invokes `ensureCloudAuth` if necessary [cmd/launch/models.go:173-184]().
*   If unauthenticated, the launcher triggers `DefaultSignIn` or the Bubble Tea sign-in flow (`RunSignIn`) to obtain user credentials [cmd/launch/selector_hooks.go:69-72](), [cmd/tui/signin.go:127-148]().

```mermaid
graph TD
    ResolveModel["resolveRunModels() in cmd/launch/launch.go"] --> CheckCloudModel{Is Cloud Model?}
    CheckCloudModel -->|Yes| EnsureAuth["ensureAuth() in cmd/launch/models.go"]
    EnsureAuth --> WhoamiCall["api.Client.Whoami(ctx) in api/client.go"]
    WhoamiCall -->|Unauthenticated| RunSignIn["RunSignIn(modelName, signInURL) in cmd/tui/signin.go"]
    WhoamiCall -->|Authenticated| ProceedExecution["Proceed to Execution"]
    CheckCloudModel -->|No| LocalInventory["Check Local Inventory / Auto-Pull"]
```
Sources: [cmd/launch/models.go:173-184](), [cmd/tui/signin.go:127-148]()

---

## 4. Config Persistence and Integration Migration

The launcher persists user configurations and model selections using the `cmd/config` package. 

*   **Config Storage**: Integration settings (such as chosen models and onboarding flags) are stored locally in configuration files managed by `config.SaveIntegration`.
*   **Legacy Aliases**: The launcher handles historical renames seamlessly. For instance, legacy `codex-app` or `codex-desktop` launch configurations are automatically migrated to the canonical `chatgpt` integration namespace upon loading [cmd/launch/integrations_test.go:107-129]().

```mermaid
graph LR
    Load["loadStoredIntegrationConfig()"] --> CheckLegacy{Legacy Name?}
    CheckLegacy -->|codex-app/codex-desktop| Migrate["Migrate to chatgpt Config"]
    CheckLegacy -->|Canonical| Read["Read config.json"]
    Migrate --> Save["config.SaveIntegration()"]
    Read --> Return["Return IntegrationConfig"]
    Save --> Return
```
Sources: [cmd/launch/integrations_test.go:107-129]()

---

## 5. Deprecated Models Handling

The `deprecated_models.go` module maintains mappings and warnings for legacy or deprecated model identifiers encountered during resolution (see unit test coverage in `cmd/launch/deprecated_models_test.go`). When a user references an obsolete model name, the launcher emits deprecation warnings and suggests modern equivalents where applicable.

Sources: [cmd/launch/integrations_test.go:1-2174]()

---

