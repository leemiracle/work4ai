<!-- source: DeepWiki mcp.deepwiki.com · repo Hmbown/CodeWhale · page 2 Configuration & Providers · fetched 2026-11-19 -->

# Configuration & Providers

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [config.example.toml](config.example.toml)
- [crates/agent/src/lib.rs](crates/agent/src/lib.rs)
- [crates/cli/src/lib.rs](crates/cli/src/lib.rs)
- [crates/config/src/lib.rs](crates/config/src/lib.rs)
- [crates/config/src/provider.rs](crates/config/src/provider.rs)
- [crates/config/src/provider_kind.rs](crates/config/src/provider_kind.rs)
- [crates/config/src/tests.rs](crates/config/src/tests.rs)
- [crates/secrets/src/lib.rs](crates/secrets/src/lib.rs)
- [crates/tui/src/client.rs](crates/tui/src/client.rs)
- [crates/tui/src/client/chat.rs](crates/tui/src/client/chat.rs)
- [crates/tui/src/config.rs](crates/tui/src/config.rs)
- [crates/tui/src/config/tests.rs](crates/tui/src/config/tests.rs)
- [crates/tui/src/config_persistence.rs](crates/tui/src/config_persistence.rs)
- [crates/tui/src/main.rs](crates/tui/src/main.rs)
- [crates/tui/src/tui/provider_picker.rs](crates/tui/src/tui/provider_picker.rs)
- [docs/CONFIGURATION.md](docs/CONFIGURATION.md)
- [docs/PROVIDERS.md](docs/PROVIDERS.md)

</details>



CodeWhale employs a multi-layered configuration system and a robust provider registry to support a wide array of LLM backends while maintaining project-specific guardrails. The system resolves settings from global defaults, user configuration files, environment variables, and project-local overrides to create a final execution context for the agent.

### System Overview

The configuration architecture is designed to be "DeepSeek-first" but "Provider-agnostic," allowing users to switch between hosted APIs (like NVIDIA NIM, OpenRouter, or Xiaomi MiMo) and local runtimes (like Ollama or vLLM) seamlessly.

Title: Configuration Resolution and Provider Flow
```mermaid
graph TD
    subgraph "Configuration Resolution"
        [Cli_Struct] -- "clap" --> [Resolved_Config]
        [Env_Vars] -- "dotenvy" --> [Resolved_Config]
        [Project_Config] -- ".codewhale/config.toml" --> [Resolved_Config]
        [User_Config] -- "~/.codewhale/config.toml" --> [Resolved_Config]
        [Global_Defaults] --> [Resolved_Config]
    end

    subgraph "Provider Registry Space"
        [Resolved_Config] --> [ApiProvider_Enum]
        [ApiProvider_Enum] --> [DeepSeekClient_HTTP]
        [ApiProvider_Enum] --> [LlmClient_Trait]
    end

    subgraph "Secrets Space"
        [OS_Keyring] -- "codewhale-secrets" --> [API_Keys]
        [Env_Vars] --> [API_Keys]
        [User_Config] --> [API_Keys]
    end

    [API_Keys] --> [DeepSeekClient_HTTP]
```
**Sources:** [crates/tui/src/main.rs:152-231](), [crates/tui/src/config.rs:41-84](), [crates/config/src/lib.rs:59-107](), [docs/CONFIGURATION.md:1-30]()

---

### 2.1 Configuration System
The configuration system is centered around the `Config` struct and the `ProviderConfigToml` schema. CodeWhale uses a hierarchical resolution strategy where CLI flags override environment variables, which in turn override project-level and then user-level TOML files.

**Key Components:**
*   **Resolution Hierarchy:** CLI flags parsed via `Cli` struct [crates/tui/src/main.rs:152-222]() → Environment variables → Project Overlay (`.codewhale/config.toml`) → User Config (`~/.codewhale/config.toml`) → Defaults.
*   **Constitution & Law:** CodeWhale enforces a hierarchy of instructions: Bundled Global Constitution → User-global constitution (`constitution.json`) → Repo-local constitution (`.codewhale/constitution.json`) → `AGENTS.md`. [docs/CONFIGURATION.md:8-30]()
*   **Thinking Mode:** Users configure `reasoning_effort` (off, low, medium, high, max) which maps to specific provider parameters like `max_completion_tokens` or `reasoning_effort` for OpenAI/DeepSeek models. [crates/tui/src/client/chat.rs:81-121](), [config.example.toml:72-82]()
*   **Persistence:** The `config_persistence.rs` module provides helpers like `mutate_config_document` to programmatically update `config.toml` using `toml_edit` to preserve user comments. [crates/tui/src/config_persistence.rs:24-44]()

For details, see [Configuration System](#2.1).

**Sources:** [crates/tui/src/config.rs:1-126](), [docs/CONFIGURATION.md:1-131](), [crates/tui/src/config_persistence.rs:1-153]()

---

### 2.2 Provider Registry & LLM Client
CodeWhale supports a diverse set of providers through a unified client interface. While DeepSeek is the primary target, the `ApiProvider` enum and `ProviderKind` metadata allow the system to handle OpenAI-compatible, Anthropic-compatible, and local backends.

| Provider ID | TOML Table | Wire Protocol | Primary Use Case |
| :--- | :--- | :--- | :--- |
| `deepseek` | `[providers.deepseek]` | `ChatCompletions` | Official DeepSeek API |
| `nvidia-nim` | `[providers.nvidia_nim]` | `ChatCompletions` | Hosted DeepSeek V4 |
| `openrouter` | `[providers.openrouter]` | `ChatCompletions` | Aggregated model access |
| `xiaomi-mimo` | `[providers.xiaomi_mimo]` | `ChatCompletions` | MiMo-V2.5 Omni/TTS models |
| `ollama` / `vllm` | `[providers.ollama]` | `ChatCompletions` | Local self-hosted inference |
| `anthropic` | `[providers.anthropic]` | `AnthropicMessages` | Native Claude models |

The `DeepSeekClient` manages HTTP communication via `reqwest`, including SSE (Server-Sent Events) parsing with backpressure handling and tool name mangling (`to_api_tool_name`) for API compatibility across different provider naming constraints. [crates/tui/src/client.rs:35-49](), [crates/tui/src/client.rs:164-188](), [crates/tui/src/client/chat.rs:159-190]()

For details, see [Provider Registry & LLM Client](#2.2).

**Sources:** [crates/config/src/lib.rs:110-186](), [docs/PROVIDERS.md:1-120](), [crates/tui/src/client.rs:1-180](), [crates/tui/src/config.rs:41-84]()

---

### 2.3 Secrets & Credentials Management
Security is handled by the `codewhale-secrets` crate. API keys are prioritized through a secure retrieval chain, supporting OS keyrings via the `keyring` crate to avoid plain-text storage.

**Workflow:**
1.  **Storage:** Users run `codewhale auth set --provider <id>` to securely store keys. The `__KEYRING__` sentinel in `config.toml` indicates the key is managed by the OS credential store. [crates/tui/src/config.rs:36-39](), [docs/PROVIDERS.md:118-121]()
2.  **Retrieval:** The system probes the `api_key` field in `ProviderConfigToml`, then environment variables (e.g., `DEEPSEEK_API_KEY`, `XIAOMI_MIMO_API_KEY`), and finally the OS keyring. [crates/config/src/lib.rs:60-89](), [docs/PROVIDERS.md:78-107]()
3.  **Audit:** Sensitive actions like credential retrieval or configuration changes are logged via `log_sensitive_event` to provide an audit trail. [crates/tui/src/config.rs:17-18]()

For details, see [Secrets & Credentials Management](#2.3).

**Sources:** [crates/config/src/lib.rs:43-45](), [docs/CONFIGURATION.md:36-60](), [docs/PROVIDERS.md:78-112]()

---

### Code Entity Mapping

The following diagram maps high-level configuration concepts to specific code entities within the `codewhale-config` and `codewhale-tui` crates.

Title: Configuration and Provider Entity Mapping
```mermaid
classDiagram
    class Config {
        +Option~String~ provider
        +Option~String~ default_text_model
        +Option~String~ reasoning_effort
        +deepseek_api_key()
    }
    class ApiProvider {
        <<enumeration>>
        Deepseek
        NvidiaNim
        Openrouter
        XiaomiMimo
        +metadata()
        +default_base_url()
        +env_vars()
    }
    class ProviderConfigToml {
        +Option~String~ api_key
        +Option~String~ base_url
        +Option~u32~ context_window
        +BTreeMap~String, String~ http_headers
    }
    class DeepSeekClient {
        +http_client: Client
        +api_provider: ApiProvider
        +create_message_chat()
        +create_message_stream()
    }
    class ProviderKind {
        <<enumeration>>
        Deepseek
        Openai
        Anthropic
        Custom
    }

    Config --> ApiProvider : "resolves to"
    ApiProvider --> ProviderKind : "maps to core kind"
    Config --> ProviderConfigToml : "deserializes tables into"
    DeepSeekClient --> ApiProvider : "configured with"
    DeepSeekClient --> Config : "reads settings from"
```
**Sources:** [crates/tui/src/config.rs:41-84](), [crates/config/src/lib.rs:60-109](), [crates/tui/src/client.rs:164-178](), [crates/config/src/provider_kind.rs:1-20]()

---

