<!-- source: DeepWiki mcp.deepwiki.com · repo jehna/humanify · page 3 CLI Commands · fetched 2026-11-16 -->

# CLI Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [src/cli/mod.rs](src/cli/mod.rs)
- [src/cli/preset.rs](src/cli/preset.rs)
- [src/main.rs](src/main.rs)

</details>



This page provides an overview of the Humanify command-line interface. The CLI is built using `clap` and provides a set of subcommands for different LLM providers, all sharing a unified argument structure and configuration resolution logic.

## Command Overview

Humanify is structured as a single binary with multiple subcommands. Each subcommand corresponds to a specific LLM provider or aggregator.

```mermaid
flowchart TD
    subgraph "CLI Entry Point"
        Main["main.rs"]
    end

    subgraph "Provider Subcommands"
        OpenAI["openai"]
        Anthropic["anthropic"]
        Gemini["gemini"]
        Ollama["ollama"]
        OpenRouter["openrouter"]
        Requesty["requesty"]
    end

    Main --> OpenAI
    Main --> Anthropic
    Main --> Gemini
    Main --> Ollama
    Main --> OpenRouter
    Main --> Requesty

    subgraph "Shared Execution Logic"
        Preset["run_preset (src/cli/preset.rs)"]
    end

    OpenAI & Anthropic & Gemini & Ollama & OpenRouter & Requesty --> Preset
```
Sources: [src/main.rs:18-26](), [src/cli/preset.rs:76-76]()

## Shared Argument Structure

All provider subcommands utilize the `SubArgs` struct, ensuring a consistent user experience regardless of the backend used.

| Argument | Flag | Description | Default |
| :--- | :--- | :--- | :--- |
| `input` | (Positional) | Filename to process, or `-` for stdin | Required |
| `output` | `-o`, `--output` | Path to write the humanified code | stdout |
| `model` | `-m`, `--model` | Override the preset's default model | Preset-specific |
| `api_key` | `-k`, `--api_key` | Override the environment variable API key | Env-specific |
| `base_url` | `--base_url` | Override the provider's default API endpoint | Preset-specific |
| `context_size`| `--context-size` | Surrounding code characters per identifier | 500 |
| `json_mode` | `--json-mode` | Strategy for enforcing JSON output | `ladder` |
| `timeout_seconds`| `--timeout-seconds`| Per-request HTTP timeout | 60s (1800s for Ollama) |
| `verbose` | `-v`, `--verbose` | Print configuration and renaming steps | `false` |
| `progress` | `--progress` | Show an identifier progress bar | `false` |

Sources: [src/main.rs:29-69](), [src/cli/preset.rs:13-14](), [src/cli/preset.rs:45-56]()

## Configuration Resolution

Humanify follows a strict hierarchy when resolving configuration values. This logic is centralized in `run_preset`.

1.  **Command Line Arguments**: Explicit flags (e.g., `--model`) always take highest priority.
2.  **Environment Variables**: If no CLI flag is provided, the system checks for provider-specific environment variables (e.g., `OPENAI_API_KEY`).
3.  **Preset Defaults**: If neither is provided, the hardcoded defaults for that specific subcommand are used.

```mermaid
flowchart TD
    subgraph "Configuration Resolution (PresetConfig)"
        CLI["CLI SubArgs"]
        Env["Environment Variables"]
        Defaults["PresetDefaults"]
        
        Final["PresetConfig Struct"]
        
        CLI -- "if Some" --> Final
        CLI -- "if None" --> Env
        Env -- "if Some" --> Final
        Env -- "if None" --> Defaults
        Defaults --> Final
    end
    
    Final --> Ladder["build_ladder()"]
    Final --> Renamer["LlmRenamer"]
```
Sources: [src/cli/preset.rs:16-23](), [src/cli/preset.rs:76-112]()

## Provider Subcommands

Details for each provider, including their default models and unique behaviors, are covered in the following child pages:

### [OpenAI Command](#3.1)
The `openai` command targets OpenAI-compatible APIs. It defaults to `gpt-4o-mini` and requires `OPENAI_API_KEY`. It supports all standard `json_mode` strategies.
For details, see [OpenAI Command](#3.1).

### [Anthropic Command](#3.2)
The `anthropic` command uses the Anthropic Messages API. It defaults to `claude-3-5-sonnet-latest`. Due to Anthropic's specific JSON requirements, it defaults to a specialized `AnthropicToolCallAndPrompt` strategy.
For details, see [Anthropic Command](#3.2).

### [Gemini Command](#3.3)
The `gemini` command utilizes Google AI Studio's OpenAI-compatible endpoint. It defaults to `gemini-1.5-flash-latest` and uses the `GEMINI_API_KEY`.
For details, see [Gemini Command](#3.3).

### [Ollama Command](#3.4)
The `ollama` command is designed for local inference. It defaults to `qwen2.5:4b`, uses a local base URL (`localhost:11434`), and features a significantly extended timeout (1800s) to accommodate CPU-bound processing.
For details, see [Ollama Command](#3.4).

### [OpenRouter and Requesty Commands](#3.5)
These commands target aggregator services that provide OpenAI-compatible interfaces for a wide variety of models. They define their own default models and environment variable keys (e.g., `OPENROUTER_API_KEY`).
For details, see [OpenRouter and Requesty Commands](#3.5).

## The Preset Pattern

Every subcommand in `src/main.rs` maps to a specific implementation in `src/cli/`. These implementations are thin wrappers that define a `PresetDefaults` struct and pass it to `run_preset`.

```rust
// Example of the preset pattern used in provider modules
pub fn run(args: Args) -> i32 {
    let defaults = PresetDefaults {
        name: "openai",
        base_url: "https://api.openai.com/v1",
        model: "gpt-4o-mini",
        api_key_env: "OPENAI_API_KEY",
        provider_kind: ProviderKind::OpenAICompat,
        timeout_seconds: 60,
    };
    run_preset(args, defaults)
}
```
Sources: [src/cli/preset.rs:32-42](), [src/cli/openai.rs:13-23]()

## Exit Codes

The CLI returns the following exit codes:
*   `0`: Success.
*   `1`: Internal error or IO failure (e.g., failed to read input or write output).
*   `2`: JavaScript parse error (the input code is not valid JS).
*   `64`: Command-line usage error (invalid arguments or invalid `json_mode` for the provider).

Sources: [src/cli/preset.rs:89-95](), [src/cli/preset.rs:168-173](), [src/main.rs:5-5]()

---

