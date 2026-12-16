<!-- source: DeepWiki mcp.deepwiki.com · repo huggingface/mlintern-plugin · page 2 Slash Commands · fetched 2026-11-24 -->

# Slash Commands

<details>
<summary>Relevant source files</summary>

The following files were used as context for generating this wiki page:

- [plugins/mlintern/commands/run.md](plugins/mlintern/commands/run.md)
- [plugins/mlintern/commands/setup.md](plugins/mlintern/commands/setup.md)
- [plugins/mlintern/scripts/lib/process.mjs](plugins/mlintern/scripts/lib/process.mjs)

</details>



The command definition layer of the `mlintern-plugin` resides within the `plugins/mlintern/commands/` directory. Claude Code discovers these commands via Markdown files containing YAML frontmatter. This frontmatter declares execution options, restricts tool usage via `allowed-tools`, disables direct model invocation, and delegates the execution payload to the underlying Node.js companion script using the `${CLAUDE_PLUGIN_ROOT}` environment variable.

```mermaid
graph TD
    Title["Command Delegation Architecture"]
    NaturalLanguage[""Claude Code User Command""] --> Frontmatter[""YAML Frontmatter plugins/mlintern/commands/*.md""]
    Frontmatter -->|"${CLAUDE_PLUGIN_ROOT}"| Companion[""Companion Script plugins/mlintern/scripts/mlintern-companion.mjs""]
    Companion --> ProcessLib[""Process Utilities plugins/mlintern/scripts/lib/process.mjs""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[plugins/mlintern/commands/run.md:1-15]`, `[plugins/mlintern/commands/setup.md:1-15]`, `[plugins/mlintern/scripts/lib/process.mjs:1-35]`

---

## 2.1. /mlintern:run

The `/mlintern:run` slash command provides an entrypoint for executing `ml-intern` tasks and coordinating background jobs. Its frontmatter defines an argument hint for options like `--model`, `--background`, `--wait`, `--status`, `--result`, and `--cancel`, while restricting tool access to `Bash(node:*)` and setting `disable-model-invocation: true`. 

When invoked, the command interpolates `$ARGUMENTS` and passes them directly to the Node.js companion script, returning stdout verbatim. For details on argument parsing, background worker lifecycles, and status flags, see [/mlintern:run](#2.1).

Sources: `[plugins/mlintern/commands/run.md:1-15]`

---

## 2.2. /mlintern:setup

The `/mlintern:setup` slash command verifies whether the `ml-intern` binary and its required runtime environment are correctly configured. It exposes an optional `--json` flag to structure its output for automated tooling. 

The command frontmatter restricts execution safety by allowing only node-based bash execution (`allowed-tools: Bash(node:*)`). For details on environment validation routines and structured JSON error reporting, see [/mlintern:setup](#2.2).

```mermaid
graph TD
    Title["Command Execution Routing"]
    RunMd[""run.md plugins/mlintern/commands/run.md""] -->|"$ARGUMENTS"| RunScript[""mlintern-companion.mjs run""]
    SetupMd[""setup.md plugins/mlintern/commands/setup.md""] -->|"$ARGUMENTS"| SetupScript[""mlintern-companion.mjs setup""]
    SetupScript --> BinaryCheck[""binaryAvailable plugins/mlintern/scripts/lib/process.mjs""]

    classDef default fill:#fff,stroke:#000,stroke-width:1px;
```
Sources: `[plugins/mlintern/commands/run.md:1-15]`, `[plugins/mlintern/commands/setup.md:1-15]`, `[plugins/mlintern/scripts/lib/process.mjs:3-10]`

---

