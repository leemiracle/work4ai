<!-- source: DeepWiki mcp.deepwiki.com · repo danielmiessler/Fabric · page 11 Glossary · fetched 2026-11-19 -->

# Glossary

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [README.ar.md](README.ar.md)
- [README.md](README.md)
- [README.zh.md](README.zh.md)
- [completions/_fabric](completions/_fabric)
- [completions/fabric.bash](completions/fabric.bash)
- [completions/fabric.fish](completions/fabric.fish)
- [data/patterns/concall_summary/system.md](data/patterns/concall_summary/system.md)
- [data/patterns/eisenhower_matrix/system.md](data/patterns/eisenhower_matrix/system.md)
- [data/patterns/generate_code_rules/system.md](data/patterns/generate_code_rules/system.md)
- [data/patterns/pattern_explanations.md](data/patterns/pattern_explanations.md)
- [data/patterns/suggest_pattern/system.md](data/patterns/suggest_pattern/system.md)
- [data/patterns/suggest_pattern/user.md](data/patterns/suggest_pattern/user.md)
- [internal/cli/chat.go](internal/cli/chat.go)
- [internal/cli/flags.go](internal/cli/flags.go)
- [internal/cli/output.go](internal/cli/output.go)
- [internal/cli/output_test.go](internal/cli/output_test.go)
- [internal/core/chatter.go](internal/core/chatter.go)
- [internal/core/chatter_test.go](internal/core/chatter_test.go)
- [internal/core/plugin_registry_test.go](internal/core/plugin_registry_test.go)
- [internal/domain/domain.go](internal/domain/domain.go)
- [internal/plugins/ai/openai_compatible/direct_models_call.go](internal/plugins/ai/openai_compatible/direct_models_call.go)
- [internal/plugins/ai/openai_compatible/providers_config.go](internal/plugins/ai/openai_compatible/providers_config.go)
- [internal/plugins/ai/openai_compatible/providers_config_test.go](internal/plugins/ai/openai_compatible/providers_config_test.go)
- [internal/plugins/ai/perplexity/perplexity.go](internal/plugins/ai/perplexity/perplexity.go)
- [scripts/pattern_descriptions/extract_patterns.py](scripts/pattern_descriptions/extract_patterns.py)
- [scripts/pattern_descriptions/pattern_descriptions.json](scripts/pattern_descriptions/pattern_descriptions.json)
- [scripts/pattern_descriptions/pattern_extracts.json](scripts/pattern_descriptions/pattern_extracts.json)

</details>



## Purpose and Scope
This page defines codebase-specific terms, architectural jargon, abbreviations, and domain concepts used throughout the Fabric framework. It bridges natural language concepts with their corresponding Go packages, structs, functions, and file paths across all subsystems (CLI, AI providers, pattern system, storage, and release tooling).

Sources: [README.md:1-29]()

---

## Core Concepts

### Pattern
A **Pattern** is the fundamental unit of AI instruction in Fabric. It consists of a directory containing a `system.md` file that defines the AI's identity, purpose, and specific execution steps.
*   **Implementation**: Patterns are loaded from the file system by database logic [internal/plugins/db/fsdb/db.go:1-50](). The `PatternsLoader` struct manages pattern paths and loading.
*   **Data Flow**: The `Chatter` component retrieves pattern content and injects it into the `System` role of the LLM request [internal/core/chatter.go:68-76]().
*   **CLI Inspection**: Users can inspect patterns using the `--readpattern <name>` flag, which prints the raw contents of the `system.md` file to the terminal [internal/cli/flags.go:43-43]().
*   **Security**: Pattern name lookups include a path traversal guard to prevent directory escape via `..` sequences [internal/cli/flags.go:28-72]().

Sources: [internal/core/chatter.go:73-217](), [internal/cli/flags.go:28-72](), [internal/plugins/db/fsdb/db.go:1-50]()

### Vendor & Plugin
A **Vendor** represents an AI provider (e.g., OpenAI, Anthropic, Ollama, Bedrock, Codex). Each vendor is implemented as a **Plugin** that satisfies the `ai.Vendor` interface.
*   **Interface**: All plugins implement the `Vendor` interface, which includes methods like `SendStream` and `Setup` [internal/plugins/ai/openai/openai.go:1-172]().
*   **PluginBase**: A helper struct `PluginBase` (and `NewVendorPluginBase`) provides common functionality like setup questions, settings management, and API key handling [internal/plugins/plugin.go:28-51]().
*   **OpenAI Compatible**: The `openai_compatible` package implements support for 150+ providers via `ProviderConfig` and `Client` structures [internal/plugins/ai/openai_compatible/providers_config.go:22-47](). This includes specific configurations for providers like Abacus, Z AI, MiniMax, and OpenCode [internal/plugins/ai/openai_compatible/providers_config_test.go:31-70](). Recent additions include `AIStupidLevel`, `CloudGPU`, `Runcrate`, `EmpirioLabs AI`, and `FuturMix` [internal/plugins/ai/openai_compatible/providers_config_test.go:56-123]().
*   **Dynamic Model Fetching**: Providers implement `ListModels` with fallback mechanisms to static lists or direct API endpoints [internal/plugins/ai/openai_compatible/providers_config.go:85-109](). For example, Abacus models can be fetched from a specific URL [internal/plugins/ai/openai_compatible/providers_config.go:111-150]().

Sources: [internal/plugins/ai/openai/openai.go:1-172](), [internal/plugins/plugin.go:28-51](), [internal/plugins/ai/openai_compatible/providers_config.go:22-150](), [internal/plugins/ai/openai_compatible/providers_config_test.go:31-123]()

### Chatter
The **Chatter** is the central orchestrator responsible for assembling the final prompt sent to an AI model. It merges the Pattern, Context, Session history, and User Input.
*   **Key Function**: `BuildSession` handles the logic of joining different prompt sections [internal/core/chatter.go:73-92](). The `Send` method orchestrates the entire chat request, including stream handling and error recording [internal/core/chatter.go:73-217]().
*   **Language Enforcement**: Dynamically appends instructions to ensure the AI responds in the language specified by the `--language` flag [internal/cli/flags.go:71-71]().

Sources: [internal/core/chatter.go:73-217](), [internal/cli/flags.go:71-71]()

---

## Technical Terms & Jargon

| Term | Definition | Code Pointer |
| :--- | :--- | :--- |
| **FSDB** | File System Database. Fabric uses the local file system to store patterns, sessions, and contexts. | [internal/plugins/db/fsdb/db.go:1-50]() |
| **Strategy** | A specific prompting technique (like Chain of Thought) stored as JSON in `~/.config/fabric/strategies/`. | [internal/cli/flags.go:28-72]() |
| **Thinking Level** | Configuration for reasoning models. Maps levels to token budgets or reasoning tags. | [internal/cli/flags.go:28-72]() |
| **ABSK** | Amazon Bedrock Security Key. A bearer token auth method for AWS Bedrock integration. | [internal/cli/flags.go:28-72]() |
| **Static Model List** | Predefined list of models for providers that do not support dynamic model discovery. Used for providers like Abacus when `modelsURL` is `static:abacus` [internal/plugins/ai/openai_compatible/providers_config.go:161-208](). | [internal/plugins/ai/openai_compatible/providers_config.go:161-208]() |
| **Shell-Complete** | Dynamic completion flag used by shell completion scripts to fetch available options at runtime. | [completions/fabric.fish:1-25]() |
| **OpenCode Session Header** | A stable per-conversation session ID carried in the `x-opencode-session` header, used by OpenCode providers for routing and caching [internal/plugins/ai/openai_compatible/providers_config.go:18-20](). | [internal/plugins/ai/openai_compatible/providers_config.go:18-20]() |
| **ImplementsResponses** | A boolean flag in `ProviderConfig` indicating whether an OpenAI-compatible provider supports OpenAI's new Responses API [internal/plugins/ai/openai_compatible/providers_config.go:27-27](). | [internal/plugins/ai/openai_compatible/providers_config.go:27-27]() |
| **Raw Mode** | A flag (`--raw`) to use the model's defaults without sending chat options like temperature or top_p. Some models, like MiniMax, require raw mode [internal/cli/flags.go:40-40](), [internal/plugins/ai/openai_compatible/providers_config.go:153-159](). | [internal/cli/flags.go:40-40]() |

Sources: [internal/cli/flags.go:28-72](), [internal/plugins/db/fsdb/db.go:1-50](), [internal/plugins/ai/openai_compatible/providers_config.go:18-20](), [internal/plugins/ai/openai_compatible/providers_config.go:27-27](), [internal/plugins/ai/openai_compatible/providers_config.go:153-208](), [completions/fabric.fish:1-25]()

---

## Architectural Diagrams

### Diagram 1: Chat Execution Data Flow
This diagram bridges user-facing natural language concepts (patterns, sessions, models) directly to their respective Go package structures and execution functions.

```mermaid
graph TD
    UserQuery["User Input (e.g., fabric -p pattern message)"] --> CLI_Main["cmd/fabric/main.go::main"]
    CLI_Main --> CLI_Init["internal/cli/cli.go::Init"]
    CLI_Init --> Flags_Struct["internal/cli/flags.go::Flags"]
    
    subgraph Core_Orchestration
        Flags_Struct --> Chatter_Send["internal/core/chatter.go::Send"]
        Chatter_Send --> Chatter_BuildSession["internal/core/chatter.go::BuildSession"]
    end
    
    subgraph Prompt_Assembly
        Chatter_BuildSession --> DB_GetPattern["internal/plugins/db/fsdb/db.go::GetPattern"]
        Chatter_BuildSession --> DB_GetSession["internal/plugins/db/fsdb/db.go::GetSession"]
        Chatter_BuildSession --> JoinPromptSections["internal/core/chatter.go::joinPromptSections"]
    end
    
    JoinPromptSections --> Vendor_Send["ai.Vendor::Send / SendStream"]
    Vendor_Send --> OpenAI_Client["internal/plugins/ai/openai/openai.go::Client"]
    OpenAI_Client --> OpenAI_Compatible_Client["internal/plugins/ai/openai_compatible/providers_config.go::Client"]
    OpenAI_Compatible_Client --> External_AI_API["External AI Provider API"]
```
Sources: [internal/core/chatter.go:73-217](), [internal/cli/flags.go:28-72](), [internal/plugins/ai/openai_compatible/providers_config.go:50-72](), [internal/plugins/ai/openai/openai.go:63-79](), [internal/plugins/db/fsdb/db.go:1-50]()

### Diagram 2: OpenAI Compatible Model Resolution
This diagram maps the natural language concept of selecting an AI provider or model to the underlying configuration and direct model resolution logic.

```mermaid
graph LR
    ModelSelection["User Model Selection (e.g., -m gpt-4o -V Abacus)"] --> CLIFlags["internal/cli/flags.go::Flags.Model / Flags.Vendor"]
    CLIFlags --> ProviderConfigLookup["internal/plugins/ai/openai_compatible/GetProviderByName"]
    
    subgraph Provider_Client_Initialization
        ProviderConfigLookup --> ProviderConfig_Struct["internal/plugins/ai/openai_compatible/ProviderConfig"]
        ProviderConfig_Struct --> NewClient_Func["internal/plugins/ai/openai_compatible/NewClient"]
        NewClient_Func --> OpenAI_Compatible_Client_Struct["internal/plugins/ai/openai_compatible/Client"]
    end
    
    OpenAI_Compatible_Client_Struct --> ListModels_Method["internal/plugins/ai/openai_compatible/Client::ListModels"]
    ListModels_Method --> CheckModelsURL{"modelsURL configured?"}
    
    CheckModelsURL -- "Yes, static:abacus" --> FetchAbacusModels["internal/plugins/ai/openai_compatible/Client::fetchAbacusModels"]
    CheckModelsURL -- "Yes, static:..." --> GetStaticModels["internal/plugins/ai/openai_compatible/Client::getStaticModels"]
    CheckModelsURL -- "Yes, URL" --> FetchModelsDirectly_URL["internal/plugins/ai/openai.go::FetchModelsDirectly"]
    CheckModelsURL -- "No" --> OpenAI_Client_ListModels["internal/plugins/ai/openai/openai.go::Client::ListModels"]
    
    FetchAbacusModels --> Abacus_Models["Abacus RouteLLM Models"]
    GetStaticModels --> Static_Configured_Models["Hardcoded Static Models"]
    FetchModelsDirectly_URL --> Direct_API_Models["Models from Direct API Call"]
    
    Abacus_Models --> ModelArray["[]string of Model Names"]
    Static_Configured_Models --> ModelArray
    Direct_API_Models --> ModelArray
    
    ModelArray --> CLIOutput["Terminal Model List / Model Cache"]
```
Sources: [internal/cli/flags.go:50-51](), [internal/plugins/ai/openai_compatible/providers_config.go:22-109](), [internal/plugins/ai/openai/openai.go:149-161]()

---

## Release System Terms

*   **Incoming PR**: A text file in `incoming/` containing changes for a specific PR, used for automated changelog generation (`ProcessIncomingPR` in `cmd/generate_changelog/internal/changelog/processing.go`) [CHANGELOG.md:1-104]()
*   **Changelog DB**: An SQLite database (`changelog.db`) caching GitHub metadata with tables for versions, commits, and pull requests [cmd/generate_changelog/changelog.db:1-43]()
*   **Walker**: `git.Walker` traverses history to identify commits since the last version tag [CHANGELOG.md:1-104]()
*   **Closed-OK Workflow**: Enabled by the `--closed-ok` flag, it allows back-filling entries from already-closed/merged PRs by bypassing open-state validation.

Sources: [CHANGELOG.md:1-104](), [cmd/generate_changelog/changelog.db:1-43]()