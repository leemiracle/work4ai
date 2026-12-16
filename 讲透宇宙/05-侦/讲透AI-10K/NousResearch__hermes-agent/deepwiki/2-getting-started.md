<!-- source: DeepWiki mcp.deepwiki.com · repo NousResearch/hermes-agent · page 2 Getting Started · fetched 2026-11-19 -->

# Getting Started

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [activate](activate)
- [activate.fish](activate.fish)
- [activate.ps1](activate.ps1)
- [hermes](hermes)
- [scripts/_activation.sh](scripts/_activation.sh)
- [scripts/install.ps1](scripts/install.ps1)
- [scripts/install.sh](scripts/install.sh)
- [setup-hermes.sh](setup-hermes.sh)
- [tests/acp_adapter/test_edit_approval.py](tests/acp_adapter/test_edit_approval.py)
- [tests/hermes_cli/test_launcher.py](tests/hermes_cli/test_launcher.py)
- [tests/hermes_cli/test_setup_pin_values.py](tests/hermes_cli/test_setup_pin_values.py)
- [tests/install/e2e-assets/source-build-env.ps1](tests/install/e2e-assets/source-build-env.ps1)
- [tests/pm/activation_support.py](tests/pm/activation_support.py)
- [tests/pm/test_activate_fish.py](tests/pm/test_activate_fish.py)
- [tests/pm/test_activate_scripts.py](tests/pm/test_activate_scripts.py)
- [tests/pm/test_activation_runtime.py](tests/pm/test_activation_runtime.py)
- [tests/pm/test_environment_script.py](tests/pm/test_environment_script.py)
- [tests/pm/test_setup_lock_format.py](tests/pm/test_setup_lock_format.py)
- [tests/scripts/install/test_install_sh_repository_stage.py](tests/scripts/install/test_install_sh_repository_stage.py)
- [tests/scripts/test_install_ps1_desktop_stage.py](tests/scripts/test_install_ps1_desktop_stage.py)
- [tests/scripts/test_install_sh_launch_handoff.py](tests/scripts/test_install_sh_launch_handoff.py)
- [tests/scripts/test_install_stage_frames.py](tests/scripts/test_install_stage_frames.py)
- [tests/scripts/test_mint_launchers.py](tests/scripts/test_mint_launchers.py)
- [website/docs/getting-started/installation.md](website/docs/getting-started/installation.md)
- [website/docs/getting-started/updating.md](website/docs/getting-started/updating.md)
- [website/docs/user-guide/windows-native.md](website/docs/user-guide/windows-native.md)

</details>



This page provides a high-level guide for installing and configuring Hermes Agent, taking you from initial setup to your first conversation. Hermes is an AI agent framework designed to run across diverse interfaces including a CLI, a terminal user interface (TUI), a messaging gateway, and a desktop application [apps/desktop/README.md:10-12]().

---

## 2.1 Installation

Hermes Agent supports multiple platforms including Linux, macOS, WSL2, native Windows, and Android (via Termux) [website/docs/getting-started/installation.md:4-5](). The installation approach utilizes `uv` for rapid Python bootstrapping alongside the package manager `pm` for dependency management [setup-hermes.sh:48-50]().

- **Linux / macOS / WSL2**: Uses the official `curl`-to-bash installation script to clone the source, set up `uv`, and delegate dependency preparation to `pm` [website/docs/getting-started/installation.md:53-56](), [website/docs/getting-started/installation.md:76-79]().
- **Native Windows**: Uses a PowerShell script to provision a portable Python environment, Node.js, and dependencies [website/docs/getting-started/installation.md:57-62](), [website/docs/getting-started/windows-native.md:94-104]().
- **Android (Termux)**: Curated dependency sets via a signed APT repository [website/docs/getting-started/installation.md:69-72]().
- **Nix Flake & Desktop GUI**: Supports reproducible deployments and desktop build bootstrapping via `hermes desktop` [website/docs/getting-started/installation.md:19-20](), [website/docs/getting-started/installation.md:64-67]().

The `hermes update` command handles automatic upgrades by pulling updates, updating dependencies, running config migrations, and restarting gateways [website/docs/getting-started/updating.md:29-38]().

### Title: Installation and Bootstrap Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserInstall["Install Hermes Agent on Linux, Windows, or Termux"]
        UserUpdate["Run hermes update to upgrade"]
    end

    subgraph "Code Entity Space"
        InstallSh[scripts/install.sh]
        InstallPs1[scripts/install.ps1]
        SetupHermesSh[setup-hermes.sh]
        ActivatePs1[activate.ps1]
        UpdateCmd[hermes update]
        DesktopBootstrapCmd[hermes desktop]
    end

    UserInstall --> |Linux/macOS/WSL2| InstallSh
    UserInstall --> |Windows PowerShell| InstallPs1
    InstallSh --> SetupHermesSh
    InstallPs1 --> ActivatePs1
    SetupHermesSh --> UpdateCmd
    ActivatePs1 --> UpdateCmd
    UserUpdate --> UpdateCmd
    UserInstall --> |Desktop GUI| DesktopBootstrapCmd
```
Sources: [scripts/install.sh:1-45](), [scripts/install.ps1:23-50](), [setup-hermes.sh:1-25](), [activate.ps1:1-28](), [website/docs/getting-started/installation.md:21-120](), [website/docs/getting-started/updating.md:29-45]()

For detailed installation methods, dependency provisioning, update commands, and platform-specific considerations, see [Installation](#2.1).

---

## 2.2 Configuration and Setup

Hermes stores configuration and runtime data under the `HERMES_HOME` directory, which defaults to `~/.hermes/` on POSIX systems and `%LOCALAPPDATA%\hermes` on Windows [scripts/install.sh:30-31](), [scripts/install.ps1:28-29]().

### Configuration Precedence

Configuration resolution follows a structured hierarchy, from highest to lowest priority:

1. **Command-line arguments** — transient overrides at invocation [scripts/install.sh:46-90]()
2. **`config.yaml`** — main settings file for non-sensitive options such as default models and enabled tools [website/docs/getting-started/updating.md:46]()
3. **`.env` file** — environment variables for secrets such as API keys and tokens [.env.example:1-20]()
4. **Built-in defaults** — fallback values embedded in the codebase

The `hermes setup` command launches an interactive wizard to configure default models, backends, credentials, and messaging platforms. The fast-lane command `hermes setup --portal` provides quick configuration for Nous Portal subscriptions [website/docs/getting-started/installation.md:151-153]().

### Title: Configuration and Provider Resolution Flow

```mermaid
graph TD
    subgraph "Natural Language Space"
        UserConfig["Configure API keys, profiles & default model"]
    end

    subgraph "Code Entity Space"
        EnvFile[.env]
        ConfigYaml[config.yaml]
        SetupWizardCmd[hermes setup]
        InstallScriptArgs[scripts/install.sh / install.ps1 CLI args]
    end

    UserConfig --> SetupWizardCmd
    SetupWizardCmd --> ConfigYaml
    SetupWizardCmd --> EnvFile
    InstallScriptArgs --> ConfigYaml
    InstallScriptArgs --> EnvFile
```
Sources: [.env.example:1-20](), [scripts/install.sh:30-31](), [scripts/install.ps1:28-29](), [website/docs/getting-started/installation.md:151-153](), [website/docs/getting-started/updating.md:46]()

For detailed explanations of the config file hierarchy, profiles, setup wizard usage, and config migrations, see [Configuration and Setup](#2.2).

---

## 2.3 Authentication and Providers

Hermes Agent supports authentication with multiple LLM providers using token mechanisms and API keys configured via environment variables and `.env` files [.env.example:1-120]().

- **OAuth Providers**: Nous Portal and Qwen OAuth use token caching and local credential storage [.env.example:120-135]()
- **API Key Providers**: OpenRouter, Anthropic, Gemini, Ollama, and others [.env.example:5-100]()
- **Secret Sources**: Credentials can be retrieved at runtime from external secret vaults.

The provider system implements a resolution chain that picks the appropriate provider and model based on configured profiles and credential availability.

### Title: Provider Authentication and Resolution

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Auth["User provides OAuth tokens or API keys"]
    end

    subgraph "Code Entity Space"
        EnvSecrets[.env and Secret Vaults]
        CredentialPools[Credential Pools and Auto-Detection]
        ProviderResolver[Provider Resolution Chain]
        LLMModules[LLM Provider Modules and Plugins]
    end

    NL_Auth --> EnvSecrets
    EnvSecrets --> CredentialPools
    CredentialPools --> ProviderResolver
    ProviderResolver --> LLMModules
```
Sources: [.env.example:1-135]()

For an exhaustive list of providers, authentication flows, credential injection, and provider resolution details, see [Authentication and Providers](#2.3).

---

## 2.4 Model Selection and Management

Selecting and managing LLM models controls conversation quality, cost, and context length.

- **Model Catalog**: Hermes dynamically fetches model catalogs from multiple providers, validating each model's availability, context window, cost, and usage metadata.
- **Nous Portal**: Subscription-based unified catalog offering 300+ models and integrated Tool Gateway support [website/docs/getting-started/installation.md:151-153]().
- **Fallback Models**: Support for default and fallback models ensures conversation robustness.

Models can be selected interactively using the `hermes model` command or configured as defaults in `config.yaml`.

### Title: Model Selection and Metadata Architecture

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_Model["User selects model and configures usage"]
    end

    subgraph "Code Entity Space"
        ModelCatalog[Model Catalog System]
        Validation[Model Validation and Context Length Discovery]
        PricingMetadata[Pricing and Usage Metadata]
        ModelConfig[Model Configurations config.yaml]
    end

    NL_Model --> ModelConfig
    ModelConfig --> ModelCatalog
    ModelCatalog --> Validation
    Validation --> PricingMetadata
```
Sources: [website/docs/getting-started/installation.md:151-153]()

For details on model catalog internals, validation, and pricing metadata, see [Model Selection and Management](#2.4).

---

# Bridging Natural Language Concepts to Code Entities

Below are diagrams bridging the understanding of Hermes subsystems from their user-facing roles in natural language to concrete code entities.

### Title: Installation and Bootstrap System Layers

```mermaid
graph TB
    subgraph "Natural Language Space"
        NL_User["User intents: Install Hermes, Run update"]
    end

    subgraph "Code Entity Space"
        InstallerScripts["Scripts: scripts/install.sh, scripts/install.ps1"]
        SetupScript["Setup: setup-hermes.sh, activate.ps1"]
        PackageManager["PM hermes pm — Python deps, Node, tools"]
        UpdateSubcommand["CLI Update: hermes update"]
        DesktopBootstrap["Desktop Bootstrap Installer: hermes desktop"]
    end

    NL_User --> InstallerScripts
    InstallerScripts --> SetupScript
    SetupScript --> PackageManager
    PackageManager --> UpdateSubcommand
    NL_User --> DesktopBootstrap
```
Sources: [scripts/install.sh:1-45](), [scripts/install.ps1:23-50](), [setup-hermes.sh:1-25](), [activate.ps1:1-28](), [website/docs/getting-started/installation.md:21-120](), [website/docs/getting-started/updating.md:29-45]()

### Title: Configuration and Provider Resolution Chain

```mermaid
graph LR
    subgraph "Natural Language Space"
        NL_UserConfig["User sets config, tokens, profiles"]
    end

    subgraph "Code Entity Space"
        EnvFile[".env API keys and secrets"]
        ConfigYaml["config.yaml main settings"]
        SetupWizardCmd["hermes setup command"]
        ProviderResolver["Provider Resolver Chain"]
        LLMProviders["LLM Provider modules / Plugins"]
    end

    NL_UserConfig --> SetupWizardCmd
    SetupWizardCmd --> EnvFile
    SetupWizardCmd --> ConfigYaml
    ConfigYaml --> ProviderResolver
    EnvFile --> ProviderResolver
    ProviderResolver --> LLMProviders
```
Sources: [.env.example:1-135]()

---

This concludes the high-level onboarding overview. For in-depth technical details on each topic, please consult the respective child pages linked above.

---

