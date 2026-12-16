<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/mlintern-plugin · page 1 Overview · fetched 2026-11-24 -->

# Overview

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [.gitignore](.gitignore)
- [README.md](README.md)
- [package.json](package.json)

</details>



The `mlintern-plugin` repository provides a Claude Code integration for Hugging Face's `ml-intern`, an open-source machine learning engineer agent [README.md:1-5](). This plugin allows users to initiate, monitor, and manage autonomous ML workflows—such as dataset loading, fine-tuning, evaluation, and model shipping—directly from a Claude Code session via custom slash commands [README.md:1-5]().

Sources: `README.md:1-5`

## Architecture & Integration

The plugin acts as a bridge between the conversational natural language interface of Claude Code and the local execution runtime of `ml-intern`. When a user invokes a slash command, the Claude Code host interprets the markdown frontmatter configuration and executes the underlying Node.js companion script (`plugins/mlintern/scripts/mlintern-companion.mjs`), which handles subcommand routing, background worker management, and state persistence.

```mermaid
graph TD
    Title[Natural Language Space to Code Entity Space Architecture]
    subgraph NaturalLanguage["Natural Language Space"]
        NL1["/mlintern:run --background ..."]
        NL2["/mlintern:setup"]
    end

    subgraph CodeEntity["Code Entity Space"]
        Cmd1["plugins/mlintern/commands/run.md"]
        Cmd2["plugins/mlintern/commands/setup.md"]
        Comp["plugins/mlintern/scripts/mlintern-companion.mjs"]
        Pkg["package.json:check"]
    end

    NL1 --> Cmd1
    NL2 --> Cmd2
    Cmd1 --> Comp
    Cmd2 --> Comp
    Pkg --> Comp
```
Sources: `README.md:11-19`, `package.json:7-9`

## Repository Layout

The repository is structured to separate plugin manifests, Claude Code slash command definitions, and companion runtime scripts. 

| Path / Entity | Role / Description |
| --- | --- |
| `package.json` | Node package configuration defining metadata and the `check` script [package.json:1-10]() |
| `.gitignore` | Ignores local node modules, session logs, and scratch files [.gitignore:1-4]() |
| `README.md` | User documentation, installation steps, and usage examples [README.md:1-69]() |
| `plugins/mlintern/` | Plugin root containing command manifests and companion runtimes |

Sources: `package.json:1-10`, `.gitignore:1-5`, `README.md:1-70`

## Child Pages & Navigation

This parent page serves as a high-level entry point. For detailed implementation and operational guides, consult the following child pages:

- **[Getting Started & Installation](#1.1)** — Covers installing the `ml-intern` binary via `uv`, adding the Hugging Face plugin marketplace, installing and reloading the plugin inside Claude Code, configuring authentication environment variables (`HF_TOKEN`, `ANTHROPIC_API_KEY`), and running the `npm check` diagnostic script [README.md:21-57](), [package.json:7-9]().
- **[Plugin Packaging & Manifests](#1.2)** — Covers `marketplace.json` and `plugin.json` schemas, version management, and how the Claude Code host discovers and loads the plugin.

Sources: `README.md:21-57`, `package.json:7-9`

---

